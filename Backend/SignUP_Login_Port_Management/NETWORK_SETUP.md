# Network Connectivity Issue - Connection Refused

## Problem

Your AWS RDS database is **not publicly accessible** and the security group is blocking connections from your Docker container.

**Error:** `Connection refused` to `database-1.cyr2k8week01.us-east-1.rds.amazonaws.com`

## Why This Happens

- Your RDS instance is in a VPC (`vpc-07836bacad79719fa`)
- **Publicly accessible: No** (as shown in AWS console)
- Security group (`sg-0a8a98a898ee5fc97`) doesn't allow inbound connections from your IP/Docker network
- Docker container running locally cannot reach the private RDS instance

## Solutions

### Option 1: Make Database Publicly Accessible (Easiest for Development)

**⚠️ Warning:** Only use this for development/testing, NOT production!

1. Go to AWS RDS Console → Select `database-1`
2. Click **Modify**
3. Under **Connectivity**, find **Public access**
4. Select **Publicly accessible: Yes**
5. Click **Continue** → **Modify DB instance**
6. Wait 2-3 minutes for the change to apply

**Then update Security Group:**
1. Go to **EC2 Console** → **Security Groups**
2. Select security group: `sg-0a8a98a898ee5fc97`
3. Click **Edit inbound rules**
4. Add rule:
   - **Type:** PostgreSQL
   - **Port:** 5432
   - **Source:** `My IP` (or `0.0.0.0/0` for testing - NOT recommended for production)
5. Click **Save rules**

### Option 2: Update Security Group Only (If DB is already public)

If your database becomes publicly accessible, just update the security group:

1. Go to **EC2 Console** → **Security Groups**
2. Find: `sg-0a8a98a898ee5fc97`
3. **Edit inbound rules**
4. Add:
   - **Type:** PostgreSQL (or Custom TCP)
   - **Port:** 5432
   - **Source:** Your public IP address (find it at https://whatismyipaddress.com/)
   - Or use `0.0.0.0/0` for testing (NOT secure for production)

### Option 3: Use AWS VPN or Bastion Host (Production-Ready)

For production, use:
- **AWS VPN** to connect to VPC
- **Bastion Host (EC2)** in the same VPC
- **AWS Systems Manager Session Manager**

## Quick Fix for Development

**Fastest solution for testing:**

1. **Make RDS publicly accessible:**
   - RDS Console → `database-1` → Modify → Publicly accessible: **Yes**

2. **Update Security Group:**
   - EC2 Console → Security Groups → `sg-0a8a98a898ee5fc97`
   - Add inbound rule: PostgreSQL, Port 5432, Source: `0.0.0.0/0` (temporary for testing)

3. **Restart Docker:**
   ```bash
   docker-compose down
   docker-compose up --build
   ```

## Verify Connection

After making changes, test connection:

```bash
# From your local machine
psql "postgresql://postgres:Unnayan%408109@database-1.cyr2k8week01.us-east-1.rds.amazonaws.com:5432/postgres"
```

Or from Docker container:
```bash
docker-compose exec api psql "postgresql://postgres:Unnayan%408109@database-1.cyr2k8week01.us-east-1.rds.amazonaws.com:5432/postgres"
```

## Security Notes

- **For Development:** Making DB publicly accessible with `0.0.0.0/0` is OK temporarily
- **For Production:** Use VPN, Bastion Host, or restrict security group to specific IPs
- **Best Practice:** Use AWS VPC endpoints or deploy your app in the same VPC

## Current Status

The API will now start even if migrations fail, but database operations won't work until connectivity is fixed.

