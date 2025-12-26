#!/usr/bin/env python3
"""
Multi-Client Local Component for Reverse Tunnel
Run this on each laptop to connect to VPS and forward localhost traffic.
Each client can use a different VPS port.
"""

import asyncio
import argparse
import logging
import struct
from typing import Dict, Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TunnelClient:
    def __init__(self, vps_ip: str, vps_port: int, local_port: int):
        self.vps_ip = vps_ip
        self.vps_port = vps_port
        self.local_port = local_port
        self.tunnel_reader: Optional[asyncio.StreamReader] = None
        self.tunnel_writer: Optional[asyncio.StreamWriter] = None
        self.client_id: Optional[int] = None
        self.connection_counter = 0
        self.active_connections: Dict[int, asyncio.StreamWriter] = {}

    async def send_to_tunnel(self, conn_id: int, data: bytes):
        """Send data to tunnel with connection ID prefix."""
        if not self.tunnel_writer:
            return
        # Format: [4 bytes conn_id][4 bytes data_len][data]
        header = struct.pack('!II', conn_id, len(data))
        self.tunnel_writer.write(header + data)
        await self.tunnel_writer.drain()

    async def handle_local_connection(self, conn_id: int, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle a connection to localhost."""
        logger.info(f"Handling local connection (conn_id: {conn_id})")

        try:
            # Forward data from localhost to tunnel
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
            logger.error(f"Error handling local connection: {e}")
        finally:
            if conn_id in self.active_connections:
                del self.active_connections[conn_id]
            writer.close()
            await writer.wait_closed()
            logger.info(f"Local connection closed (conn_id: {conn_id})")

    async def process_tunnel_data(self):
        """Process incoming data from tunnel."""
        try:
            while True:
                # Read header: [4 bytes conn_id][4 bytes data_len]
                header = await self.tunnel_reader.readexactly(8)
                conn_id, data_len = struct.unpack('!II', header)
                
                if data_len == 0:
                    # Connection close signal
                    if conn_id in self.active_connections:
                        writer = self.active_connections[conn_id]
                        del self.active_connections[conn_id]
                        writer.close()
                        await writer.wait_closed()
                        logger.info(f"Received close signal for connection {conn_id}")
                    continue

                data = await self.tunnel_reader.readexactly(data_len)
                
                if conn_id not in self.active_connections:
                    # New connection - connect to localhost
                    logger.info(f"New tunnel connection (conn_id: {conn_id}), connecting to localhost:{self.local_port}")
                    try:
                        local_reader, local_writer = await asyncio.open_connection(
                            'localhost', self.local_port
                        )
                        # Add to active connections first
                        self.active_connections[conn_id] = local_writer
                        # Start handling this local connection (reads from localhost and forwards to tunnel)
                        asyncio.create_task(self.handle_local_connection(conn_id, local_reader, local_writer))
                        # Forward the initial data
                        local_writer.write(data)
                        await local_writer.drain()
                    except Exception as e:
                        logger.error(f"Failed to connect to localhost:{self.local_port}: {e}")
                        continue
                else:
                    # Forward to existing local connection
                    try:
                        self.active_connections[conn_id].write(data)
                        await self.active_connections[conn_id].drain()
                    except Exception as e:
                        logger.error(f"Error forwarding to local connection {conn_id}: {e}")
                        if conn_id in self.active_connections:
                            del self.active_connections[conn_id]

        except asyncio.IncompleteReadError:
            logger.info("Tunnel connection closed")
        except Exception as e:
            logger.error(f"Error processing tunnel data: {e}")

    async def connect(self):
        """Connect to VPS tunnel server and register."""
        max_retries = 5
        retry_delay = 5

        for attempt in range(max_retries):
            try:
                logger.info(f"Connecting to tunnel server at {self.vps_ip}:9999 (attempt {attempt + 1}/{max_retries})...")
                self.tunnel_reader, self.tunnel_writer = await asyncio.open_connection(
                    self.vps_ip, 9999
                )
                
                # Send registration
                registration_msg = f"REGISTER:{self.vps_port}:{self.local_port}\n"
                logger.info(f"Registering: VPS port {self.vps_port} -> localhost:{self.local_port}")
                self.tunnel_writer.write(registration_msg.encode())
                await self.tunnel_writer.drain()

                # Wait for registration response
                response = await self.tunnel_reader.readline()
                response_str = response.decode().strip()

                if response_str.startswith("OK:"):
                    parts = response_str.split(":")
                    self.client_id = int(parts[1])
                    assigned_port = int(parts[2])
                    logger.info(f"✓ Registration successful! Client ID: {self.client_id}, VPS Port: {assigned_port}")
                    logger.info(f"✓ Your file browser is now accessible at: http://{self.vps_ip}:{assigned_port}")
                    
                    # Start processing tunnel data
                    await self.process_tunnel_data()
                    break
                elif response_str.startswith("ERROR:"):
                    logger.error(f"Registration failed: {response_str}")
                    self.tunnel_writer.close()
                    await self.tunnel_writer.wait_closed()
                    raise Exception(f"Registration error: {response_str}")
                else:
                    logger.error(f"Unexpected registration response: {response_str}")
                    self.tunnel_writer.close()
                    await self.tunnel_writer.wait_closed()
                    raise Exception(f"Unexpected response: {response_str}")

            except ConnectionRefusedError:
                logger.warning(f"Connection refused. Retrying in {retry_delay} seconds...")
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
            except Exception as e:
                logger.error(f"Connection error: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                else:
                    raise

    async def start(self):
        """Start the tunnel client."""
        while True:
            try:
                await self.connect()
            except KeyboardInterrupt:
                logger.info("Client shutting down...")
                break
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                logger.info("Reconnecting in 5 seconds...")
                await asyncio.sleep(5)


async def main():
    parser = argparse.ArgumentParser(description='Multi-Client Reverse Tunnel Client (Run on Local Machine)')
    parser.add_argument('--vps-ip', type=str, required=True,
                       help='VPS IP address (e.g., 34.231.243.233)')
    parser.add_argument('--vps-port', type=int, required=True,
                       help='Port to use on VPS (e.g., 8080, 8081, 8082 - each laptop should use a different port)')
    parser.add_argument('--local-port', type=int, required=True,
                       help='Local port where file browser is running (e.g., 8080)')
    args = parser.parse_args()

    client = TunnelClient(args.vps_ip, args.vps_port, args.local_port)
    try:
        await client.start()
    except KeyboardInterrupt:
        logger.info("Client shutting down...")


if __name__ == '__main__':
    asyncio.run(main())

