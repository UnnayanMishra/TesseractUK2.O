#!/usr/bin/env python3
"""
Multi-Client VPS Server Component for Reverse Tunnel
Supports multiple clients, each with their own VPS port.
"""

import asyncio
import argparse
import logging
import struct
from typing import Dict, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClientTunnel:
    """Represents a single client's tunnel connection."""
    def __init__(self, client_id: int, vps_port: int, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        self.client_id = client_id
        self.vps_port = vps_port
        self.reader = reader
        self.writer = writer
        self.connection_counter = 0
        self.active_connections: Dict[int, asyncio.StreamWriter] = {}
        self.addr = writer.get_extra_info('peername')

    async def send_to_tunnel(self, conn_id: int, data: bytes):
        """Send data to tunnel with connection ID prefix."""
        # Format: [4 bytes conn_id][4 bytes data_len][data]
        header = struct.pack('!II', conn_id, len(data))
        self.writer.write(header + data)
        await self.writer.drain()

    async def handle_tunnel_data(self):
        """Handle incoming data from the tunnel."""
        try:
            while True:
                # Read header: [4 bytes conn_id][4 bytes data_len]
                header = await self.reader.readexactly(8)
                conn_id, data_len = struct.unpack('!II', header)
                
                if data_len == 0:
                    # Connection close signal
                    if conn_id in self.active_connections:
                        writer = self.active_connections[conn_id]
                        del self.active_connections[conn_id]
                        writer.close()
                        await writer.wait_closed()
                    continue

                data = await self.reader.readexactly(data_len)
                
                # Forward to the corresponding public connection
                if conn_id in self.active_connections:
                    try:
                        self.active_connections[conn_id].write(data)
                        await self.active_connections[conn_id].drain()
                    except Exception as e:
                        logger.error(f"Error forwarding to connection {conn_id}: {e}")
                        if conn_id in self.active_connections:
                            del self.active_connections[conn_id]
                else:
                    logger.warning(f"Received data for unknown connection {conn_id}")

        except asyncio.IncompleteReadError:
            logger.info(f"Tunnel connection closed for client {self.client_id} (port {self.vps_port})")
        except Exception as e:
            logger.error(f"Error handling tunnel data for client {self.client_id}: {e}")
        finally:
            # Close all active connections
            for conn_id, writer in list(self.active_connections.items()):
                try:
                    writer.close()
                    await writer.wait_closed()
                except:
                    pass
            self.active_connections.clear()
            self.writer.close()
            await self.writer.wait_closed()

    async def handle_public_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle incoming public connection for this client."""
        addr = writer.get_extra_info('peername')
        logger.info(f"New public connection from {addr} for client {self.client_id} (port {self.vps_port})")

        conn_id = self.connection_counter
        self.connection_counter += 1
        self.active_connections[conn_id] = writer

        try:
            # Forward data from public connection to tunnel
            async def forward_to_tunnel():
                try:
                    while True:
                        data = await reader.read(4096)
                        if not data:
                            break
                        await self.send_to_tunnel(conn_id, data)
                except Exception as e:
                    logger.error(f"Error forwarding to tunnel: {e}")
                finally:
                    # Send close signal
                    await self.send_to_tunnel(conn_id, b'')
                    if conn_id in self.active_connections:
                        del self.active_connections[conn_id]

            await forward_to_tunnel()

        except Exception as e:
            logger.error(f"Error handling public connection: {e}")
        finally:
            if conn_id in self.active_connections:
                del self.active_connections[conn_id]
            writer.close()
            await writer.wait_closed()
            logger.info(f"Public connection from {addr} closed (conn_id: {conn_id})")


class MultiClientTunnelServer:
    def __init__(self):
        self.client_counter = 0
        self.clients: Dict[int, ClientTunnel] = {}  # client_id -> ClientTunnel
        self.port_to_client: Dict[int, int] = {}  # vps_port -> client_id
        self.public_servers: Dict[int, asyncio.Server] = {}  # vps_port -> Server

    async def handle_registration(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle client registration and tunnel setup."""
        addr = writer.get_extra_info('peername')
        client_id = None
        
        try:
            # Read registration message: "REGISTER:VPS_PORT:LOCAL_PORT"
            data = await asyncio.wait_for(reader.read(1024), timeout=10.0)
            if not data:
                writer.close()
                await writer.wait_closed()
                return

            message = data.decode().strip()
            logger.info(f"Registration request from {addr}: {message}")

            if not message.startswith("REGISTER:"):
                logger.error(f"Invalid registration message: {message}")
                writer.write(b"ERROR: Invalid registration format\n")
                await writer.drain()
                writer.close()
                await writer.wait_closed()
                return

            # Parse registration
            parts = message.split(":")
            if len(parts) != 3:
                logger.error(f"Invalid registration format: {message}")
                writer.write(b"ERROR: Invalid registration format\n")
                await writer.drain()
                writer.close()
                await writer.wait_closed()
                return

            try:
                vps_port = int(parts[1])
                local_port = int(parts[2])
            except ValueError:
                logger.error(f"Invalid port numbers in registration: {message}")
                writer.write(b"ERROR: Invalid port numbers\n")
                await writer.drain()
                writer.close()
                await writer.wait_closed()
                return

            # Check if port is already in use
            if vps_port in self.port_to_client:
                logger.warning(f"Port {vps_port} already in use by client {self.port_to_client[vps_port]}")
                writer.write(f"ERROR: Port {vps_port} already in use\n".encode())
                await writer.drain()
                writer.close()
                await writer.wait_closed()
                return

            # Create new client
            client_id = self.client_counter
            self.client_counter += 1

            client_tunnel = ClientTunnel(client_id, vps_port, reader, writer)
            self.clients[client_id] = client_tunnel
            self.port_to_client[vps_port] = client_id

            # Create public server for this client's port
            public_server = await asyncio.start_server(
                client_tunnel.handle_public_connection,
                '0.0.0.0',
                vps_port
            )
            self.public_servers[vps_port] = public_server

            # Send success response
            writer.write(f"OK:{client_id}:{vps_port}\n".encode())
            await writer.drain()

            logger.info(f"Client {client_id} registered successfully on port {vps_port} (local port: {local_port})")
            logger.info(f"Public server listening on 0.0.0.0:{vps_port} for client {client_id}")

            # Start handling tunnel data
            async with public_server:
                await client_tunnel.handle_tunnel_data()

        except asyncio.TimeoutError:
            logger.error(f"Registration timeout from {addr}")
            writer.close()
            await writer.wait_closed()
        except Exception as e:
            logger.error(f"Error during registration: {e}")
            writer.close()
            await writer.wait_closed()
        finally:
            # Cleanup
            if client_id is not None and client_id in self.clients:
                client_tunnel = self.clients[client_id]
                vps_port = client_tunnel.vps_port
                
                # Close public server
                if vps_port in self.public_servers:
                    self.public_servers[vps_port].close()
                    await self.public_servers[vps_port].wait_closed()
                    del self.public_servers[vps_port]
                
                # Remove from mappings
                if vps_port in self.port_to_client:
                    del self.port_to_client[vps_port]
                del self.clients[client_id]
                
                logger.info(f"Client {client_id} disconnected, cleaned up port {vps_port}")

    async def start(self):
        """Start the multi-client tunnel server."""
        # Registration server (for clients to connect and register)
        registration_server = await asyncio.start_server(
            self.handle_registration,
            '0.0.0.0',
            9999  # Registration port
        )
        logger.info(f"Registration server listening on 0.0.0.0:9999")
        logger.info(f"Waiting for clients to register...")

        async with registration_server:
            await registration_server.serve_forever()


async def main():
    parser = argparse.ArgumentParser(description='Multi-Client Reverse Tunnel Server (Run on VPS)')
    args = parser.parse_args()

    server = MultiClientTunnelServer()
    try:
        await server.start()
    except KeyboardInterrupt:
        logger.info("Server shutting down...")


if __name__ == '__main__':
    asyncio.run(main())

