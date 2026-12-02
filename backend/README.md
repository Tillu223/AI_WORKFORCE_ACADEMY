# AI Workforce Academy - Backend

FastAPI-based backend for the AI Workforce Academy platform with LangChain, Bedrock, and PostgreSQL integration.

## 🛠️ Tech Stack

- **Framework:** FastAPI
- **Language:** Python 3.11+
- **ORM:** SQLAlchemy (async)
- **Database:** PostgreSQL with pgvector
- **AI/ML:** LangChain, LangGraph, Amazon Bedrock
- **Authentication:** Python-jose, PassLib
- **Validation:** Pydantic
- **Testing:** pytest, pytest-asyncio
- **Code Quality:** Black, Ruff, MyPy

## 📁 Structure

```
app/
├── api/
│   └── v1/
│       ├── endpoints/          # API route handlers
│       └── router.py           # Router setup
├── core/                       # Core configuration
├── models/                     # Database models
├── schemas/                    # Pydantic schemas (API contracts)
├── services/                   # Business logic
├── repositories/               # Database access layer
├── agents/                     # LangGraph agents
├── rag/                        # RAG pipeline
├── llm/                        # LLM integrations
├── tools/                      # LLM tools
├── ingestion/                  # Document ingestion
├── auth/                       # Authentication
├── integrations/
│   ├── aws/                    # AWS services
│   └── microsoft/              # Microsoft integrations
├── utils/                      # Utilities
├── config.py                   # Configuration
├── database.py                 # Database setup
└── main.py                     # App entry point
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ with pgvector extension
- Docker and Docker Compose
- AWS account with Bedrock access
- pip or poetry

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-workforce-academy.git
   cd ai-workforce-academy/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   # OR with development dependencies
   pip install -e ".[dev]"
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start PostgreSQL**
   ```bash
   docker-compose up -d postgres
   ```

6. **Run migrations**
   ```bash
   alembic upgrade head
   ```

7. **Start the server**
   ```bash
   uvicorn app.main:app --reload
   ```

   API will be available at `http://localhost:8000`
   API documentation: `http://localhost:8000/docs`

## 📋 API Endpoints

Base URL: `/api/v1`

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - Register new user
- `POST /auth/refresh` - Refresh token
- `POST /auth/logout` - Logout

### Trainees
- `GET /trainees/{id}` - Get trainee profile
- `GET /trainees/{id}/courses` - Get assigned courses
- `GET /trainees/{id}/progress` - Get learning progress

### Mentors
- `GET /mentors/{id}` - Get mentor profile
- `GET /mentors/{id}/trainees` - Get assigned trainees

### Courses
- `GET /courses` - List all courses
- `GET /courses/{id}` - Get course details
- `POST /courses/{id}/enroll` - Enroll in course

### Chat/AI
- `POST /chat/message` - Send message to AI
- `GET /chat/history` - Get chat history
- `POST /chat/clear` - Clear chat history

### Documents (RAG)
- `POST /documents/upload` - Upload document
- `GET /documents` - List documents
- `DELETE /documents/{id}` - Delete document

### Admin
- `GET /admin/users` - List all users
- `GET /admin/analytics` - System analytics

Full API documentation available at `/docs` when server is running.

## 🧪 Testing

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/unit/test_auth.py -v
```

### Run async tests
```bash
pytest -k "test_" -v --asyncio-mode=auto
```

## 📦 Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Add new table"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback one migration
```bash
alembic downgrade -1
```

### View migration history
```bash
alembic current
alembic history
```

## 🔐 Security

- Passwords hashed with bcrypt
- JWT tokens for authentication
- API rate limiting
- CORS properly configured
- Environment variables for secrets
- SQL injection prevention via SQLAlchemy ORM
- CSRF protection for state-changing operations

## 🧠 AI Integration

### Bedrock Models
- **LLM:** anthropic.claude-3-sonnet-20240229-v1:0
- **Embeddings:** amazon.titan-embed-text-v2:0

### LangChain
- Document loading and splitting
- Vector store for embeddings
- RAG pipeline for retrieval

### LangGraph
- Agentic workflows
- State management
- Tool calling

## 📝 Code Quality

### Format code
```bash
black app tests
```

### Lint code
```bash
ruff check app tests
ruff check --fix app tests
```

### Type checking
```bash
mypy app
```

### Pre-commit hook
Create `.git/hooks/pre-commit`:
```bash
#!/bin/bash
black app tests
ruff check --fix app tests
pytest
```

## 🚀 Deployment

### Local Development
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Docker
```bash
docker build -t aiwa-backend .
docker run -p 8000:8000 --env-file .env aiwa-backend
```

### AWS Deployment
See main project deployment documentation.

## 📚 Architecture Principles

1. **Separation of Concerns**
   - Models: Database entities
   - Schemas: API contracts
   - Services: Business logic
   - Repositories: Data access

2. **Async First**
   - All database operations are async
   - Use `asyncio` for concurrent operations

3. **RAG Pipeline**
   - Document ingestion
   - Vector embeddings
   - Semantic search
   - Context retrieval

4. **Role-Based Access**
   - User roles: Trainee, Mentor, Admin
   - Document-level isolation
   - Resource-level permissions

## 🐛 Troubleshooting

### PostgreSQL connection error
- Check `DATABASE_URL` in `.env`
- Verify PostgreSQL is running
- Check credentials

### Bedrock API error
- Verify AWS credentials
- Check AWS region is `ap-southeast-2`
- Confirm Bedrock access is enabled

### Migration errors
- Run `alembic stamp head` if database is out of sync
- Delete problematic migration file and regenerate

## 📝 Logging

Logs are JSON formatted and sent to CloudWatch (in production).

Configuration in `app/core/logging_config.py`

## 🔗 Related Documentation

- [Main README](../README.md)
- [Architecture Docs](../docs/architecture/)
- [API Docs](../docs/api/)
- [Database Schema](../docs/database/)
