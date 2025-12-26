#!/bin/bash
# One-line tunnel starter
# Usage: curl -s https://raw.githubusercontent.com/YOUR_USERNAME/TesseractUk/main/ExposeUsingAWS/start_tunnel.sh | bash -s 8080

VPS_IP="34.231.243.233"
VPS_PORT="${1:-8080}"
LOCAL_PORT="${2:-8080}"

# Download client
curl -s -o /tmp/client_multi.py https://raw.githubusercontent.com/YOUR_USERNAME/TesseractUk/main/ExposeUsingAWS/client_multi.py

# Run it
python3 /tmp/client_multi.py --vps-ip "$VPS_IP" --vps-port "$VPS_PORT" --local-port "$LOCAL_PORT"

