# Database

Database schema, initialization scripts, and seed data for the AI Workforce Academy.

## Structure

```
database/
├── init/          # Database initialization scripts
├── seeds/         # Sample data for development
└── schemas/       # Database schema documentation
```

## Setup

The database is PostgreSQL 15+ with pgvector extension for semantic search.

### Quick Start

```bash
docker-compose up -d postgres
cd backend
alembic upgrade head
```

## Documentation

See the main README for database setup and migration instructions.

Alembic is used for database versioning and migrations.
