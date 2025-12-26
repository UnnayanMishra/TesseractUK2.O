#!/usr/bin/env python3
"""
VPS Server Component for Reverse Tunnel
Run this on your VPS to accept connections and forward them to the local client.
"""

import asyncio
import argparse
import logging
import struct
from typing import Optional, Dict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TunnelServer:
    def __init__(self, port: int):
        self.port = port
        self.tunnel_reader: Optional[asyncio.StreamReader] = None
        self.tunnel_writer: Optional[asyncio.StreamWriter] = None
        self.tunnel_connected = False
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

    async def handle_tunnel_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle the tunnel connection from the local client."""
        addr = writer.get_extra_info('peername')
        logger.info(f"Tunnel client connected from {addr}")
        
        self.tunnel_reader = reader
        self.tunnel_writer = writer
        self.tunnel_connected = True

        try:
            while True:
                # Read header: [4 bytes conn_id][4 bytes data_len]
                header = await reader.readexactly(8)
                if not header:
                    break
                
                conn_id, data_len = struct.unpack('!II', header)
                data = await reader.readexactly(data_len)
                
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
            logger.info("Tunnel connection closed")
        except Exception as e:
            logger.error(f"Error handling tunnel connection: {e}")
        finally:
            self.tunnel_connected = False
            self.tunnel_reader = None
            self.tunnel_writer = None
            # Close all active connections
            for conn_id, writer in list(self.active_connections.items()):
                try:
                    writer.close()
                    await writer.wait_closed()
                except:
                    pass
            self.active_connections.clear()
            writer.close()
            await writer.wait_closed()
            logger.info("Tunnel client disconnected")

    async def handle_public_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle incoming connections from the internet (public connections)."""
        addr = writer.get_extra_info('peername')
        logger.info(f"New public connection from {addr}")

        if not self.tunnel_connected:
            logger.warning("No tunnel client connected, closing public connection")
            writer.close()
            await writer.wait_closed()
            return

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

    async def start(self):
        """Start the tunnel server."""
        # Tunnel connection server (for client to connect)
        tunnel_server = await asyncio.start_server(
            self.handle_tunnel_connection,
            '0.0.0.0',
            9999  # Tunnel control port
        )
        logger.info(f"Tunnel server listening on 0.0.0.0:9999")

        # Public connection server (for internet to connect)
        public_server = await asyncio.start_server(
            self.handle_public_connection,
            '0.0.0.0',
            self.port
        )
        logger.info(f"Public server listening on 0.0.0.0:{self.port}")
        logger.info(f"Waiting for tunnel client to connect...")

        async with tunnel_server, public_server:
            await asyncio.gather(
                tunnel_server.serve_forever(),
                public_server.serve_forever()
            )


async def main():
    parser = argparse.ArgumentParser(description='Reverse Tunnel Server (Run on VPS)')
    parser.add_argument('--port', type=int, default=8080,
                       help='Port to expose to the internet (default: 8080)')
    args = parser.parse_args()

    server = TunnelServer(args.port)
    try:
        await server.start()
    except KeyboardInterrupt:
        logger.info("Server shutting down...")


if __name__ == '__main__':
    asyncio.run(main())
