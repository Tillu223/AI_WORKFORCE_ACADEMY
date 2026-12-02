# AI Workforce Academy - API Documentation

## Overview

The AI Workforce Academy backend provides a comprehensive REST API for managing learning, assessments, assignments, and AI-powered coaching. The API is built with FastAPI and provides OpenAPI/Swagger documentation at `/docs`.

**Base URL**: `http://localhost:8000/api/v1`

---

## Authentication

All protected endpoints require a Bearer token in the Authorization header:

```
Authorization: Bearer <access_token>
```

### Token Lifecycle

- **Access Token**: Expires in 30 minutes (configurable)
- **Refresh Token**: Expires in 7 days (configurable)

---

## API Endpoints

### Authentication Endpoints

#### Register User
- **POST** `/auth/register`
- **Description**: Create a new user account
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "username": "username",
    "full_name": "Full Name",
    "password": "securepassword",
    "department": "Engineering"
  }
  ```
- **Response** (200):
  ```json
  {
    "message": "Registration successful",
    "user": {
      "id": 1,
      "email": "user@example.com",
      "username": "username",
      "full_name": "Full Name"
    }
  }
  ```

#### Login
- **POST** `/auth/login`
- **Description**: Authenticate user and get tokens
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "securepassword"
  }
  ```
- **Response** (200):
  ```json
  {
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "token_type": "bearer"
  }
  ```

#### Refresh Token
- **POST** `/auth/refresh`
- **Description**: Get new access token using refresh token
- **Request Body**:
  ```json
  {
    "refresh_token": "eyJhbGc..."
  }
  ```
- **Response** (200):
  ```json
  {
    "access_token": "eyJhbGc...",
    "token_type": "bearer"
  }
  ```

#### Logout
- **POST** `/auth/logout`
- **Description**: Logout user (client-side token cleanup)
- **Response** (200):
  ```json
  {
    "message": "Logout successful"
  }
  ```

---

### User Management Endpoints

#### Get User
- **GET** `/users/{user_id}`
- **Description**: Get user details by ID
- **Response** (200):
  ```json
  {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "full_name": "Full Name",
    "is_active": true,
    "is_verified": false,
    "created_at": "2024-01-01T12:00:00",
    "updated_at": "2024-01-01T12:00:00",
    "last_login": "2024-01-02T14:30:00"
  }
  ```

#### List Users
- **GET** `/users?tenant_id=1&skip=0&limit=100`
- **Description**: List active users for a tenant
- **Query Parameters**:
  - `tenant_id` (required): Tenant ID to filter by
  - `skip` (optional): Number of records to skip (default: 0)
  - `limit` (optional): Maximum records to return (default: 100)
- **Response** (200): Array of user objects

#### Update User
- **PUT** `/users/{user_id}`
- **Description**: Update user information
- **Request Body**:
  ```json
  {
    "full_name": "Updated Name",
    "bio": "User bio",
    "avatar_url": "https://example.com/avatar.jpg",
    "department": "Engineering"
  }
  ```
- **Response** (200): Updated user object

#### Deactivate User
- **DELETE** `/users/{user_id}`
- **Description**: Deactivate user account
- **Response** (200):
  ```json
  {
    "message": "User deactivated successfully"
  }
  ```

---

## Health Check

#### Health Status
- **GET** `/health`
- **Description**: Check API and database health
- **Response** (200):
  ```json
  {
    "status": "healthy",
    "database": "connected"
  }
  ```

---

## Error Handling

All errors return appropriate HTTP status codes with detailed error messages:

| Status | Description |
|--------|-------------|
| 400 | Bad Request - Invalid input or business logic violation |
| 401 | Unauthorized - Invalid or missing authentication token |
| 403 | Forbidden - User lacks permission for the action |
| 404 | Not Found - Resource does not exist |
| 500 | Internal Server Error - Server error |

### Error Response Format
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Database Schema

### Core Tables

**Users Table**
- `id` (Integer, Primary Key)
- `email` (String, Unique)
- `username` (String, Unique)
- `full_name` (String)
- `password_hash` (String)
- `bio` (String, Optional)
- `avatar_url` (String, Optional)
- `department` (String, Optional)
- `tenant_id` (Integer, Foreign Key → Tenant)
- `entra_id` (String, Optional) - For Entra ID integration
- `is_active` (Boolean, Default: True)
- `is_verified` (Boolean, Default: False)
- `last_login` (DateTime, Optional)
- `created_at` (DateTime)
- `updated_at` (DateTime)

**Roles Table**
- `id` (Integer, Primary Key)
- `name` (String)
- `description` (String)
- `is_system` (Boolean) - System roles vs custom roles
- `tenant_id` (Integer, Foreign Key → Tenant)
- `created_at` (DateTime)

**Permissions Table**
- `id` (Integer, Primary Key)
- `name` (String)
- `description` (String)
- `resource` (String) - Resource being protected
- `action` (String) - Action allowed (create, read, update, delete)
- `created_at` (DateTime)

**UserRole Association**
- `user_id` (Integer, Foreign Key → User)
- `role_id` (Integer, Foreign Key → Role)

**RolePermission Association**
- `role_id` (Integer, Foreign Key → Role)
- `permission_id` (Integer, Foreign Key → Permission)

---

## Configuration

### Environment Variables

```env
# Application
APP_NAME=AI Workforce Academy
ENVIRONMENT=development
DEBUG=false

# Server
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Security
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_workforce_academy
DATABASE_ECHO=false
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# AWS
AWS_REGION=ap-southeast-2
AWS_S3_BUCKET=ai-workforce-academy-dev

# Bedrock
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0

# RAG
CHUNK_SIZE=1024
CHUNK_OVERLAP=256
PGVECTOR_DIMENSION=1536
```

---

## Development

### Running the API Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload
```

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## Testing

### Running Tests

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/repositories/test_user_repository.py

# Run specific test
pytest tests/repositories/test_user_repository.py::test_create_user
```

### Test Structure

```
backend/tests/
├── conftest.py                 # Shared fixtures
├── repositories/
│   ├── __init__.py
│   └── test_user_repository.py
├── services/
│   ├── __init__.py
│   └── test_user_service.py
└── __init__.py
```

---

## Security Best Practices

1. **Secret Key**: Change `SECRET_KEY` in production
2. **HTTPS**: Always use HTTPS in production
3. **CORS**: Configure `CORS_ORIGINS` appropriately
4. **Rate Limiting**: Implement rate limiting for public endpoints
5. **Input Validation**: All inputs validated via Pydantic
6. **SQL Injection**: Protected via SQLAlchemy ORM
7. **Password Security**: Passwords hashed with bcrypt
8. **Token Security**: JWT tokens signed with SECRET_KEY

---

## Next Steps

The following endpoints are planned for Phase 3:

- Learning Paths API
- Courses API
- Assessments API
- Assignments API
- Documents & RAG API
- Chat/AI Coaching API
- Analytics API
- Admin API

---

**Last Updated**: 2024-12-03  
**Version**: 0.1.0
