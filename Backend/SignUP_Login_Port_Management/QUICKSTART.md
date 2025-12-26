# Quick Start Guide

## Prerequisites

- Python 3.11+ (for local development)
- Docker and Docker Compose (for containerized deployment)
- Access to AWS RDS PostgreSQL database

## Option 1: Docker Compose (Recommended)

### Step 1: Create Environment File

```bash
cp env.example .env
```

Edit `.env` and update:
- `DATABASE_URL` with your actual database credentials
- `SECRET_KEY` with a strong random string (you can generate one with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)

### Step 2: Start with Docker Compose

```bash
docker-compose up --build
```

This will:
- Build the Docker image
- Run database migrations automatically
- Start the API server on port 8000

### Step 3: Access the API

- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Option 2: Local Development

### Step 1: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Create Environment File

```bash
cp env.example .env
```

Edit `.env` with your database credentials.

### Step 4: Run Migrations

```bash
alembic upgrade head
```

### Step 5: Start Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the startup script:

```bash
./start.sh
```

## First Steps After Starting

### 1. Create Your First User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "SecurePassword123!",
    "full_name": "Admin User"
  }'
```

### 2. Login to Get Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "SecurePassword123!"
  }'
```

Save the `access_token` from the response.

### 3. Access Protected Endpoints

```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Database Connection

Make sure your AWS RDS database is accessible:

1. **Check Security Groups**: Ensure your IP or VPC is allowed
2. **Network Access**: If database is not publicly accessible, use:
   - VPN connection
   - Bastion host
   - AWS Systems Manager Session Manager

## Troubleshooting

### Database Connection Error

- Verify `DATABASE_URL` format: `postgresql://user:password@host:port/dbname`
- Check network connectivity
- Verify security group rules

### Migration Errors

```bash
# Check migration status
docker-compose exec api alembic current

# Create new migration if needed
docker-compose exec api alembic revision --autogenerate -m "Description"
docker-compose exec api alembic upgrade head
```

### Port Already in Use

Change the port in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Use port 8001 instead
```

## Next Steps

- Review the full [README.md](README.md) for detailed documentation
- Explore API endpoints at http://localhost:8000/docs
- Set up production environment variables
- Configure CORS for your frontend

