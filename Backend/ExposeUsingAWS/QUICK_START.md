# Quick Start - Download and Run from GitHub

## Method 1: Direct Download and Run (One Command)

### For Laptop 1 (Port 8080):
```bash
curl -o client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/client_multi.py && python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8080 --local-port 8080
```

### For Laptop 2 (Port 8081):
```bash
curl -o client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/client_multi.py && python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8081 --local-port 8080
```

### For Laptop 3 (Port 8082):
```bash
curl -o client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/client_multi.py && python3 client_multi.py --vps-ip 34.231.243.233 --vps-port 8082 --local-port 8080
```

## Method 2: Using the Setup Script

### Step 1: Download and run setup script
```bash
curl -o setup_client.sh https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/setup_client.sh
chmod +x setup_client.sh
```

### Step 2: Run with your port
```bash
# Laptop 1
./setup_client.sh 8080 8080

# Laptop 2
./setup_client.sh 8081 8080

# Laptop 3
./setup_client.sh 8082 8080
```

## Method 3: Simple One-Liner Function

Add this to your `~/.bashrc` or `~/.zshrc`:

```bash
tunnel() {
    local vps_port=${1:-8080}
    local local_port=${2:-8080}
    curl -s -o /tmp/client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/client_multi.py
    python3 /tmp/client_multi.py --vps-ip 34.231.243.233 --vps-port "$vps_port" --local-port "$local_port"
}
```

Then just run:
```bash
tunnel 8080 8080  # Laptop 1
tunnel 8081 8080  # Laptop 2
tunnel 8082 8080  # Laptop 3
```

## Important Notes

1. **Replace `YOUR_USERNAME/YOUR_REPO`** with your actual GitHub username and repository name
2. **Make sure the file path is correct** in the GitHub URL
3. **Each laptop needs a different VPS port** (8080, 8081, 8082, etc.)
4. **File browser must be running** on localhost before starting the tunnel

## Example GitHub URL Format

If your repo is: `https://github.com/UnnayanMishra/TesseractUk`

Then the raw URL would be:
```
https://raw.githubusercontent.com/UnnayanMishra/TesseractUk/main/ExposeUsingAWS/client_multi.py
```

Or if your default branch is `master`:
```
https://raw.githubusercontent.com/UnnayanMishra/TesseractUk/master/ExposeUsingAWS/client_multi.py
```

## Prerequisites

- Python 3.7+ installed
- File browser running on localhost
- VPS server (`server_multi.py`) running on VPS

