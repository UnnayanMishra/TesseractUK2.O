#!/bin/bash
# Quick setup script to download and run the tunnel client

VPS_IP="34.231.243.233"
VPS_PORT="${1:-8080}"  # Default to 8080 if not provided
LOCAL_PORT="${2:-8080}"  # Default to 8080 if not provided

echo "[*] Downloading client_multi.py from GitHub..."
curl -o client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/ExposeUsingAWS/client_multi.py

if [ ! -f "client_multi.py" ]; then
    echo "[!] Failed to download client_multi.py"
    exit 1
fi

echo "[+] Downloaded successfully!"
echo "[*] Starting tunnel client..."
echo "[*] VPS Port: $VPS_PORT, Local Port: $LOCAL_PORT"

python3 client_multi.py --vps-ip "$VPS_IP" --vps-port "$VPS_PORT" --local-port "$LOCAL_PORT"

