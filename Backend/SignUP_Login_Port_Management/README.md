# Tesseract UK Backend API

A professional FastAPI backend application with user authentication, CRUD operations, and soft delete functionality.

## Features

- ✅ User Signup and Login
- ✅ JWT Token-based Authentication
- ✅ Complete CRUD Operations
- ✅ Soft Delete Functionality
- ✅ Role-based Authorization (User/Superuser)
- ✅ Database Migrations with Alembic
- ✅ Docker & Docker Compose Support
- ✅ PostgreSQL Database Support

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - ORM for database operations
- **Alembic** - Database migrations
- **PostgreSQL** - Database (AWS RDS)
- **JWT** - Token-based authentication
- **Docker** - Containerization

## Project Structure

```
SignUP_Login_Port_Management/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   └── users.py         # User CRUD endpoints
│   │   └── dependencies.py      # Authentication dependencies
│   ├── core/
│   │   ├── config.py            # Application configuration
│   │   ├── database.py          # Database connection
│   │   └── security.py           # Security utilities (JWT, password hashing)
│   ├── models/
│   │   └── user.py              # User database model
│   ├── schemas/
│   │   ├── user.py              # User Pydantic schemas
│   │   └── common.py            # Common schemas
│   └── main.py                  # FastAPI application
├── alembic/                     # Database migrations
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Docker image configuration
├── docker-compose.yml           # Docker Compose configuration
└── README.md                    # This file
```

## Setup Instructions

### 1. Environment Variables

Create a `.env` file in the root directory:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@database-1.cyv2d8bwa01.us-east-1.rds.amazonaws.com:5432/dbname

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production-use-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Configuration
API_V1_PREFIX=/api/v1
PROJECT_NAME=Tesseract UK Backend
DEBUG=True
```

**Important:** Replace the `DATABASE_URL` with your actual database credentials and ensure your database is accessible from your network.

### 2. Install Dependencies (Local Development)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Migrations

```bash
# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 4. Run Application (Local Development)

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API Documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Docker Setup

### Using Docker Compose

1. **Create `.env` file** (as described above)

2. **Build and start containers:**

```bash
docker-compose up --build
```

This will:
- Build the Docker image
- Run database migrations automatically
- Start the API server

3. **Stop containers:**

```bash
docker-compose down
```

### Using Docker Only

```bash
# Build image
docker build -t tesseract-backend .

# Run container
docker run -p 8000:8000 --env-file .env tesseract-backend
```

## API Endpoints

### Authentication

- `POST /api/v1/auth/signup` - Create a new user account
- `POST /api/v1/auth/login` - Login and get access token

### Users (Requires Authentication)

- `GET /api/v1/users/me` - Get current user information
- `GET /api/v1/users` - Get list of users (with pagination and search)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `POST /api/v1/users` - Create user (Superuser only)
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Soft delete user

### Health Check

- `GET /` - Root endpoint
- `GET /health` - Health check endpoint

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <your_access_token>
```

### Example: Login and Use Token

```bash
# 1. Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'

# Response:
# {
#   "access_token": "eyJ...",
#   "token_type": "bearer"
# }

# 2. Use token to access protected endpoint
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer eyJ..."
```

## Database Connection

The application is configured to connect to AWS RDS PostgreSQL instance:
- **Endpoint:** `database-1.cyv2d8bwa01.us-east-1.rds.amazonaws.com`
- **Port:** `5432`

**Note:** Since the database is not publicly accessible, ensure you:
1. Connect from within the same VPC, or
2. Use a VPN/Bastion host, or
3. Configure security groups to allow your IP address

## Soft Delete

All delete operations are soft deletes. Deleted records have:
- `deleted_at` timestamp set
- `is_active` set to `false`

Soft-deleted records are automatically excluded from queries.

## User Roles

- **Regular User:** Can manage their own account
- **Superuser:** Can manage all users and has additional permissions

## Development

### Create a New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

## Production Considerations

1. **Change SECRET_KEY** - Use a strong, random secret key
2. **Set DEBUG=False** - Disable debug mode
3. **Configure CORS** - Update allowed origins in `app/main.py`
4. **Use Environment Variables** - Never commit `.env` file
5. **Database Security** - Use SSL connections for production
6. **Rate Limiting** - Consider adding rate limiting
7. **Logging** - Set up proper logging
8. **Monitoring** - Add health checks and monitoring

## Troubleshooting

### Database Connection Issues

- Verify database credentials in `.env`
- Check network connectivity to RDS instance
- Verify security group rules allow connections
- Check if database is publicly accessible or use VPN

### Migration Issues

```bash
# Check current migration status
alembic current

# View migration history
alembic history

# Create a new migration if needed
alembic revision --autogenerate -m "Fix migration"
```

## License

This project is proprietary software for Tesseract UK.

