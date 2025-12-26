# Integration Guide - File Browser + Tunnel

Your file browser script now automatically starts the reverse tunnel after launching file browser!

## What Was Added

1. **`start_tunnel_client()` function** - Automatically starts the tunnel client
2. **Integration in `main()`** - Tunnel starts after file browser is running
3. **Configuration section** - Easy to configure VPS settings

## How to Configure

### Step 1: Edit the Configuration

Open `DownloadFilleBrowser.py` and find this section (around line 390):

```python
# ===== CONFIGURE TUNNEL SETTINGS =====
# VPS Configuration - CHANGE THESE VALUES
VPS_IP = "34.231.243.233"  # Your VPS IP address
VPS_PORT = 8080  # CHANGE THIS: Each laptop should use a different port (8080, 8081, 8082, etc.)
ENABLE_TUNNEL = True  # Set to False to disable tunnel
```

### Step 2: Set Unique Port for Each Laptop

**Laptop 1:**
```python
VPS_PORT = 8080
```

**Laptop 2:**
```python
VPS_PORT = 8081
```

**Laptop 3:**
```python
VPS_PORT = 8082
```

And so on...

### Step 3: Ensure client_multi.py is Available

The script will look for `client_multi.py` in these locations (in order):
1. `../ExposeUsingAWS/client_multi.py` (recommended)
2. Same directory as the script
3. Current working directory

**Recommended:** Copy `client_multi.py` to the same directory structure:
```
TesseractUk/
├── ExposeUsingAWS/
│   ├── client_multi.py  ← Keep here
│   └── server_multi.py
└── Mac/
    └── DoownloadFileBrowser/
        ├── DownloadFilleBrowser.py  ← Your script
        └── client_multi.py  ← Copy here too (optional, for backup)
```

## How It Works

1. User runs `DownloadFilleBrowser.py`
2. Script installs/starts file browser
3. File browser starts on localhost (e.g., port 8080)
4. **Automatically starts tunnel client** in background
5. Tunnel connects to VPS and exposes file browser
6. User can access file browser at `http://VPS_IP:VPS_PORT` from anywhere!

## Output Example

When you run the script, you'll see:

```
[*] Starting FileBrowser on port 8080...
[+] FileBrowser is running on port 8080

[*] Setting up reverse tunnel...
[*] Starting reverse tunnel: localhost:8080 -> 34.231.243.233:8080
[+] Tunnel client started successfully!
[+] Your file browser is accessible at: http://34.231.243.233:8080
[+] Local access: http://localhost:8080

[*] Opening FileBrowser at http://localhost:8080
[*] Login with username: username, password: xxxxxxxxxxxx
[*] Remote access: http://34.231.243.233:8080
```

## Disabling Tunnel

If you want to disable the tunnel (for local-only use):

```python
ENABLE_TUNNEL = False
```

## Troubleshooting

### "Tunnel client not found"
- Make sure `client_multi.py` is in one of the search locations
- Copy `client_multi.py` to the same directory as your script

### "Tunnel setup failed"
- Check that VPS server (`server_multi.py`) is running
- Verify VPS IP and port are correct
- Check Security Group allows the port
- Ensure port is not already in use by another laptop

### Tunnel not connecting
- Verify VPS server is running: `python3 server_multi.py` on VPS
- Check network connectivity to VPS
- Verify Security Group rules

## Testing

1. **Start VPS server** (once, on VPS):
   ```bash
   python3 server_multi.py
   ```

2. **Run your script on Laptop 1**:
   ```bash
   python3 DownloadFilleBrowser.py
   ```
   (Make sure `VPS_PORT = 8080` in the script)

3. **Access from anywhere**: `http://34.231.243.233:8080`

4. **Repeat on other laptops** with different `VPS_PORT` values

## Summary

- ✅ Tunnel starts automatically after file browser
- ✅ Each laptop uses unique VPS port
- ✅ No manual tunnel setup needed
- ✅ Works seamlessly with your existing script

Just configure the `VPS_PORT` for each laptop and you're done!

