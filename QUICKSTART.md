# 🚀 Quick Start Guide

Get the AI Workforce Academy up and running in 15 minutes.

## ⚡ Prerequisites Check

```powershell
# Run environment verification
.\scripts\check-environment.ps1
```

You need:
- Python 3.11+ ✓
- Node.js 18+ ✓
- Docker Desktop ✓
- Git ✓

## 1️⃣ Clone & Navigate

```powershell
cd path\to\ai-workforce-academy
```

## 2️⃣ Configure Environment

### Backend Configuration
```powershell
cd backend
cp .env.example .env
# Edit .env with your settings (or use defaults for local dev)
cd ..
```

### Frontend Configuration
```powershell
cd frontend
cp .env.example .env.local
# Update NEXT_PUBLIC_API_URL=http://localhost:8000
cd ..
```

## 3️⃣ Start Database Services

```powershell
# Start PostgreSQL, pgAdmin, and Redis
docker-compose up -d

# Verify containers are running
docker-compose ps
```

Access:
- **PgAdmin:** http://localhost:5050 (admin/admin)
- **PostgreSQL:** localhost:5432

## 4️⃣ Setup Backend

**Terminal 1 - Backend:**
```powershell
cd backend

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run database migrations (after first setup)
alembic upgrade head

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend is running at:
- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

## 5️⃣ Setup Frontend

**Terminal 2 - Frontend:**
```powershell
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend is running at:
- **App:** http://localhost:3000

## ✅ Verification

### Backend Check
```
curl http://localhost:8000/
```
Expected response:
```json
{
  "message": "AI Workforce Academy API",
  "version": "0.1.0",
  "status": "running"
}
```

### API Documentation
Visit: http://localhost:8000/docs

### Frontend Check
Visit: http://localhost:3000

You should see the Next.js default page.

## 📚 Useful Commands

### Backend Commands
```powershell
# Activate venv (if not already active)
cd backend
.\venv\Scripts\Activate.ps1

# Run tests
pytest

# Run with coverage
pytest --cov=app

# Format code
black app tests

# Lint code
ruff check app tests

# Type checking
mypy app

# View API documentation
# Browser: http://localhost:8000/docs
```

### Frontend Commands
```powershell
cd frontend

# Type checking
npm run type-check

# Linting
npm run lint

# Testing
npm test

# Build for production
npm run build

# Start production build locally
npm run start
```

### Database Commands
```powershell
# View database in pgAdmin
# Browser: http://localhost:5050
# Server: postgres
# Username: postgres
# Password: postgres

# Create new migration
cd backend
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

### Docker Commands
```powershell
# View all containers
docker-compose ps

# View logs
docker-compose logs postgres

# Stop all services
docker-compose down

# Stop specific service
docker-compose stop postgres

# Rebuild containers
docker-compose up -d --build
```

## 🔐 Configuration Notes

### Local Development Defaults

```env
# Backend (.env)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_workforce_academy
AWS_REGION=ap-southeast-2
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
DEBUG=true
```

```env
# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
```

### Switching to Production Values

Before deploying, update:
1. Backend `.env` with AWS credentials
2. Frontend `.env.local` with production API URL
3. Database connection strings
4. JWT secrets
5. CORS origins

## 🚨 Troubleshooting

### "Port 3000 already in use"
```powershell
# Use different port
npm run dev -- -p 3001
```

### "Port 8000 already in use"
```powershell
# Use different port
uvicorn app.main:app --reload --port 8001
```

### "PostgreSQL won't start"
```powershell
# Check Docker resources
docker stats

# Full restart
docker-compose down
docker-compose up -d
```

### "Dependencies not installing"
```powershell
# Backend
pip cache purge
pip install -r requirements.txt

# Frontend
npm cache clean --force
npm install
```

### "Database migrations error"
```powershell
cd backend

# Check current migration status
alembic current

# View all migrations
alembic history

# Reset and reinitialize
alembic downgrade base
alembic upgrade head
```

### "Permission denied" on scripts
```powershell
# Allow script execution in current session
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

## 📱 Project Structure Quick Reference

```
ai-workforce-academy/
├── frontend/              # React/Next.js app
│   ├── src/
│   │   └── app/          # Next.js pages
│   └── package.json
├── backend/              # FastAPI app
│   ├── app/
│   │   └── main.py       # Entry point
│   └── requirements.txt
├── database/             # DB schemas and seeds
├── docs/                 # Documentation
├── scripts/              # Helper scripts
├── docker-compose.yml    # Services config
├── README.md             # Main docs
└── QUICKSTART.md        # This file
```

## 🔗 Key Files to Know

| File | Purpose |
|------|---------|
| `backend/.env` | Backend configuration |
| `frontend/.env.local` | Frontend configuration |
| `docker-compose.yml` | Local services |
| `backend/requirements.txt` | Python dependencies |
| `frontend/package.json` | Node.js dependencies |
| `backend/app/main.py` | Backend entry point |
| `frontend/src/app/page.tsx` | Frontend home page |

## 📞 Getting Help

### View Full Documentation
- Main: `README.md`
- Setup Details: `SETUP_COMPLETE.md`
- Backend: `backend/README.md`
- Frontend: `frontend/README.md`

### Common Issues Directory
- PostgreSQL issues: See Docker docs
- Python issues: See backend/README.md
- Node.js issues: See frontend/README.md

### API Documentation
When backend is running, visit: http://localhost:8000/docs

## 🎯 Next Development Tasks

After getting everything running:

1. **Create first API endpoint** - Try adding a simple `/api/v1/users` endpoint
2. **Setup authentication** - Implement JWT token generation
3. **Create database models** - Define User, Course models
4. **Build frontend pages** - Create basic layout components
5. **Write tests** - Add unit tests for key functions

## ⏱️ Typical Development Workflow

```powershell
# Terminal 1: Backend
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev

# Terminal 3: Use for git/other commands
cd ai-workforce-academy
# (use for git, docker, etc.)
```

## 💡 Pro Tips

1. **Keep three terminals open** - Backend, Frontend, and General
2. **Use hot reload** - Both backend and frontend reload on file changes
3. **Check API docs** - Swagger UI at `/docs` is your friend
4. **Watch console** - Backend and frontend logs are invaluable for debugging
5. **Git often** - Commit changes regularly
6. **Test locally** - Test API with Swagger UI before frontend integration

## 📋 Checklist Before Starting Development

- [ ] Environment check passed
- [ ] `.env` files configured
- [ ] Docker containers running
- [ ] Database accessible (pgAdmin)
- [ ] Backend starts without errors
- [ ] Frontend builds without errors
- [ ] Can access http://localhost:3000
- [ ] Can access http://localhost:8000/docs

## 🎉 You're Ready!

```powershell
# Confirm everything is working
curl http://localhost:8000/health
# Should return: {"status":"healthy"}

# Visit frontend
# Browser: http://localhost:3000

# Start coding! 🚀
```

---

**Last Updated:** December 2, 2024  
**Status:** Ready for Development  
**Estimated Setup Time:** 10-15 minutes
