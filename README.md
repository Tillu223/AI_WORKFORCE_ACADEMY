# AI Workforce Academy

A comprehensive AI-powered learning and mentorship platform designed to bridge the gap between workforce training and industry-ready skills development.

## 🎯 Overview

AI Workforce Academy combines advanced LLM capabilities with structured learning paths, personalized mentorship, and real-time AI coaching to create an intelligent workforce development ecosystem.

**Key Features:**
- Personalized learning pathways with AI-driven recommendations
- Real-time AI chatbot for 24/7 support and guidance
- Mentor-trainee pairing with AI-enhanced collaboration
- Adaptive assessments with intelligent feedback
- Role-based access control for trainees, mentors, and administrators
- Microsoft Teams integration for seamless workplace integration

## 🏗️ Architecture

### Technology Stack

**Frontend:**
- Next.js 15+ with React 19+
- TypeScript for type safety
- Tailwind CSS for styling
- Responsive design

**Backend:**
- Python 3.11+
- FastAPI for high-performance APIs
- Pydantic for data validation
- SQLAlchemy with async support

**AI & ML:**
- Amazon Bedrock for foundation models
- LangChain for orchestration
- LangGraph for agentic workflows
- Retrieval-Augmented Generation (RAG)

**Database:**
- PostgreSQL with pgvector for semantic search
- Alembic for migrations
- SQLAlchemy ORM

**Cloud & Infrastructure:**
- AWS ap-southeast-2 (Sydney region)
- Amazon S3 for document storage
- Amazon RDS PostgreSQL
- AWS App Runner or ECS for deployment
- AWS CloudWatch for monitoring

**Authentication & Authorization:**
- Microsoft Entra ID (Azure AD)
- Role-Based Access Control (RBAC)
- Role types: Trainee, Mentor, Admin

## 📁 Project Structure

```
ai-workforce-academy/
├── frontend/              # Next.js frontend application
├── backend/               # FastAPI backend services
├── database/              # Database schemas and migrations
├── teams-app/             # Microsoft Teams bot (future)
├── infrastructure/        # AWS infrastructure as code
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── tests/                 # End-to-end and integration tests
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ and npm/yarn
- Python 3.11+
- PostgreSQL 15+
- Docker and Docker Compose
- AWS account with Bedrock access
- Git and GitHub

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-workforce-academy.git
   cd ai-workforce-academy
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

3. **Start PostgreSQL with Docker**
   ```bash
   docker-compose up -d
   ```

4. **Backend setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

5. **Frontend setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📚 Documentation

- [Architecture Design](docs/architecture/)
- [API Documentation](docs/api/)
- [Database Schema](docs/database/)
- [Security Guidelines](docs/security/)
- [Deployment Guide](docs/deployment/)
- [User Guides](docs/user-guides/)

## 🔐 Security

- Role-based access control (RBAC)
- Document-level isolation per client
- Secure API authentication
- Environment-based configuration
- Regular security audits

**Never commit secrets or API keys.** Use `.env.local` for local development.

## 📋 Development Guidelines

### Code Organization

- **Features** are organized by business domain (auth, trainee, mentor, admin)
- **Services** contain business logic
- **Repositories** handle database operations
- **Agents** manage AI/LLM interactions
- **RAG** handles document ingestion and retrieval
- **Schemas** define API contracts (keep separate from models)
- **Models** represent database entities

### Branching Strategy

- `main` - Production-ready code
- `develop` - Development branch
- `feature/*` - Feature branches
- `bugfix/*` - Bug fix branches
- `hotfix/*` - Hotfix branches

### Commit Messages

Follow conventional commits:
- `feat: Add new feature`
- `fix: Fix bug`
- `docs: Update documentation`
- `refactor: Restructure code`
- `test: Add or update tests`

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes and commit
3. Push and create a Pull Request
4. Request review from team members
5. Merge after approval

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 📞 Support

For questions or support:
- 📧 Email: support@aiworkforceacademy.com
- 💬 GitHub Issues: [Report a bug](https://github.com/yourusername/ai-workforce-academy/issues)
- 📖 Wiki: [Knowledge Base](https://github.com/yourusername/ai-workforce-academy/wiki)

---

**Last Updated:** December 2024
**Version:** 0.1.0 (Initial Setup Phase)
