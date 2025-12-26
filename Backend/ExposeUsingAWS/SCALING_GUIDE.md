# Scaling Guide - Multiple Laptops with Different Ports

This guide explains how to set up the reverse tunnel for multiple laptops, each accessing their file browser through different VPS ports.

## Architecture

```
Internet → VPS:PORT1 → Tunnel1 → Laptop1 → localhost:8080
Internet → VPS:PORT2 → Tunnel2 → Laptop2 → localhost:8080
Internet → VPS:PORT3 → Tunnel3 → Laptop3 → localhost:8080
```

Each laptop gets its own unique VPS port, but can run file browser on the same local port (8080).

## Setup Instructions

### Step 1: Update VPS Server (One Time)

**On your VPS**, replace `server.py` with `server_multi.py`:

1. Upload `server_multi.py` to your VPS (same way you did before)
2. Stop the old server (Ctrl+C if running)
3. Run the new multi-client server:

```bash
python3 server_multi.py
```

You should see:
```
Registration server listening on 0.0.0.0:9999
Waiting for clients to register...
```

**Keep this running!** This single server handles all clients.

### Step 2: Security Group Configuration

Make sure your Security Group allows:
- **Port 9999** - For client registration (already done)
- **Port 8080, 8081, 8082, etc.** - For each laptop's public access

Since you have "All traffic" from `0.0.0.0/0`, you're already set! But if you want to be specific, add rules for:
- 8080, 8081, 8082, 8083, 8084, etc. (one per laptop)

### Step 3: Setup Each Laptop

**On each laptop**, use `client_multi.py` with a **unique VPS port**:

#### Laptop 1:
```bash
cd /Users/username/Desktop/TesseractUk/ExposeUsingAWS
python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8080 --local-port 8080
```
Access: `http://34.231.243.233:8080`

#### Laptop 2:
```bash
cd /Users/username/Desktop/TesseractUk/ExposeUsingAWS
python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8081 --local-port 8080
```
Access: `http://34.231.243.233:8081`

#### Laptop 3:
```bash
cd /Users/username/Desktop/TesseractUk/ExposeUsingAWS
python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8082 --local-port 8080
```
Access: `http://34.231.243.233:8082`

And so on...

## Important Notes

1. **Each laptop must use a DIFFERENT `--vps-port`**
   - Laptop 1: 8080
   - Laptop 2: 8081
   - Laptop 3: 8082
   - etc.

2. **All laptops can use the same `--local-port`** (usually 8080 where file browser runs)

3. **The VPS server (`server_multi.py`) runs ONCE** and handles all clients

4. **Each laptop runs its own client** (`client_multi.py`)

## Integration with Your File Browser Script

You can integrate this into your `DownloadFilleBrowser.py` script. After starting file browser, automatically start the tunnel:

```python
import subprocess
import asyncio

def start_tunnel(vps_ip, vps_port, local_port):
    """Start the reverse tunnel client."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    client_path = os.path.join(script_dir, "client_multi.py")
    
    # Start tunnel in background
    subprocess.Popen([
        "python3", client_path,
        "--vps-ip", vps_ip,
        "--vps-port", str(vps_port),
        "--local-port", str(local_port)
    ])
    
    print(f"[+] Tunnel started: localhost:{local_port} -> {vps_ip}:{vps_port}")
    print(f"[+] Access your file browser at: http://{vps_ip}:{vps_port}")

# After starting file browser:
filebrowser_port = start_filebrowser(script_dir, username)
if filebrowser_port:
    # Assign unique VPS port (you can make this configurable)
    vps_port = 8080  # Change this per laptop: 8080, 8081, 8082, etc.
    start_tunnel("34.231.243.233", vps_port, filebrowser_port)
```

## Port Assignment Strategy

### Option 1: Manual Assignment
- Assign each laptop a port when setting up
- Laptop 1: 8080
- Laptop 2: 8081
- etc.

### Option 2: Auto-Discovery (Advanced)
You could modify the client to:
1. Try ports starting from 8080
2. If port is taken, try next one
3. Register with first available port

### Option 3: Configuration File
Create a config file on each laptop:
```json
{
  "vps_ip": "34.231.243.233",
  "vps_port": 8080,
  "local_port": 8080
}
```

## Testing

1. **Start VPS server** (once):
   ```bash
   python3 server_multi.py
   ```

2. **Start file browser on Laptop 1** (runs on localhost:8080)

3. **Start client on Laptop 1**:
   ```bash
   python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8080 --local-port 8080
   ```

4. **Test access**: Open `http://34.231.243.233:8080` from anywhere

5. **Repeat for other laptops** with different `--vps-port` values

## Troubleshooting

### "Port already in use" error
- Another laptop is using that VPS port
- Choose a different `--vps-port` for this laptop

### "Connection refused"
- VPS server not running
- Security Group not configured
- Wrong VPS IP address

### Multiple laptops can't connect
- Make sure each uses a different `--vps-port`
- Check Security Group allows all the ports you're using

## Summary

- **1 VPS server** (`server_multi.py`) handles all clients
- **N laptops** each run `client_multi.py` with unique `--vps-port`
- Each laptop's file browser accessible at `http://VPS_IP:UNIQUE_PORT`
- All laptops can run file browser on same local port (8080)

