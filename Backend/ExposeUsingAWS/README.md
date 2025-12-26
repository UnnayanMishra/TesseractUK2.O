# Reverse Tunnel - Expose Localhost via VPS

A Python-based reverse tunnel solution that allows you to expose your localhost application to the internet through your VPS (EC2 instance).

## How It Works

```
Internet → VPS:VPS_PORT → Tunnel → Local Machine → localhost:LOCAL_PORT
```

1. **Server (VPS)**: Listens on a public port and maintains a tunnel connection with the client
2. **Client (Local)**: Connects to the VPS and forwards traffic between the tunnel and your localhost application

## Prerequisites

- Python 3.7 or higher
- VPS (EC2 instance) with public IP: `34.231.243.233`
- Network access from your local machine to the VPS
- Your localhost application running on a specific port

## Setup Instructions

### 1. VPS Configuration

#### Security Group Settings
Ensure your EC2 Security Group allows inbound traffic on:
- **Port 9999** (tunnel control port) - from your local machine IP or `0.0.0.0/0`
- **Port 8080** (or your chosen public port) - from `0.0.0.0/0` for public access

#### Firewall Settings (if applicable)
If your VPS has a firewall enabled (ufw/iptables), allow the ports:

```bash
# For Ubuntu/Debian with ufw
sudo ufw allow 9999/tcp
sudo ufw allow 8080/tcp  # or your chosen port

# For CentOS/RHEL with firewalld
sudo firewall-cmd --permanent --add-port=9999/tcp
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload
```

### 2. Upload Files to VPS

Upload `server.py` to your VPS:

```bash
# Using SCP
scp server.py ec2-user@34.231.243.233:~/

# Or using SFTP, or any other method
```

### 3. Run the Server on VPS

SSH into your VPS and run:

```bash
# Make executable
chmod +x server.py

# Run server (exposing port 8080)
python3 server.py --port 8080
```

The server will:
- Listen on port `9999` for tunnel connections from the client
- Listen on port `8080` (or your specified port) for public internet connections

### 4. Run the Client on Local Machine

On your local machine, run:

```bash
# Make executable
chmod +x client.py

# Connect to VPS and forward localhost:3000
python3 client.py --vps-ip 34.231.243.233 --vps-port 8080 --local-port 3000
```

Replace:
- `3000` with your actual localhost port
- `8080` with the port you want to expose on the VPS

## Usage Examples

### Example 1: Expose a Web Server on Port 3000

**On VPS:**
```bash
python3 server.py --port 8080
```

**On Local Machine:**
```bash
python3 client.py --vps-ip 34.231.243.233 --vps-port 8080 --local-port 3000
```

**Access from anywhere:**
```
http://34.231.243.233:8080
```

### Example 2: Expose a Flask App on Port 5000

**On VPS:**
```bash
python3 server.py --port 9000
```

**On Local Machine:**
```bash
python3 client.py --vps-ip 34.231.243.233 --vps-port 9000 --local-port 5000
```

**Access from anywhere:**
```
http://34.231.243.233:9000
```

## Architecture Details

### Protocol
- Uses binary protocol with connection IDs to handle multiple concurrent connections
- Format: `[4 bytes conn_id][4 bytes data_len][data]`
- Connection ID 0 is reserved for control messages

### Connection Flow
1. Client establishes persistent tunnel connection to VPS (port 9999)
2. Public user connects to VPS public port (e.g., 8080)
3. VPS forwards connection data through tunnel to client
4. Client connects to localhost and bridges the connection
5. Data flows bidirectionally through the tunnel

## Troubleshooting

### "Connection refused" error
- Ensure the server is running on the VPS
- Check that port 9999 is open in Security Group
- Verify VPS firewall settings

### "No tunnel client connected" warning
- Ensure the client is running and connected
- Check network connectivity between local machine and VPS
- Verify the VPS IP address is correct

### Port already in use
- Choose a different port using `--port` argument
- Check what's using the port: `sudo lsof -i :8080` (Linux/Mac)

### Cannot access from internet
- Verify Security Group allows inbound traffic on the public port
- Check VPS firewall settings
- Ensure the server is listening on `0.0.0.0` (not just `127.0.0.1`)

## Security Considerations

⚠️ **Important Security Notes:**

1. **No Authentication**: This implementation has no authentication. Anyone who knows your VPS IP and port can access your localhost application.

2. **For Production Use**, consider:
   - Adding authentication tokens
   - Using SSH tunneling instead
   - Implementing TLS/SSL encryption
   - Restricting Security Group to specific IPs

3. **Current Setup**: Since you mentioned inbound/outbound rules are `0.0.0.0`, the tunnel is accessible from anywhere. This is fine for development/testing but not recommended for production.

## Why Python?

- **Built-in Libraries**: Uses only Python standard library (`asyncio`, `socket`) - no external dependencies
- **Cross-platform**: Works on Mac, Windows, and Linux
- **Easy to Modify**: Simple, readable code that's easy to customize
- **Async Support**: Efficient handling of multiple concurrent connections

## Files

- `server.py` - VPS server component (run on EC2 instance)
- `client.py` - Local client component (run on your machine)
- `requirements.txt` - Dependencies (none required, uses stdlib)
- `README.md` - This file

## Support

For issues or questions, check:
1. VPS Security Group settings
2. Firewall rules on VPS
3. Network connectivity between local machine and VPS
4. That both server and client are running

