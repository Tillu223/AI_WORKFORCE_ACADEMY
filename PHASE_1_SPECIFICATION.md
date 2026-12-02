# PHASE 1: COMPREHENSIVE SPECIFICATION & ARCHITECTURE
## AI Workforce Academy - Enterprise Training Platform

**Status**: AWAITING APPROVAL  
**Date**: December 2, 2024  
**Version**: 1.0

---

## TABLE OF CONTENTS

1. [Software Requirements Specification (SRS)](#1-software-requirements-specification-srs)
2. [System Architecture](#2-system-architecture)
3. [Database Design (ER Diagram)](#3-database-design-er-diagram)
4. [API Specification](#4-api-specification)
5. [RAG & AI Agent Workflow](#5-rag--ai-agent-workflow)
6. [Security & Authorization Model](#6-security--authorization-model)
7. [AWS Architecture (ap-southeast-2)](#7-aws-architecture-ap-southeast-2)
8. [Cost Analysis & Budget Planning](#8-cost-analysis--budget-planning)
9. [Development Roadmap (Phases 2-13)](#9-development-roadmap-phases-2-13)
10. [Success Criteria & Completion Checklist](#10-success-criteria--completion-checklist)

---

## 1. SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

### 1.1 Executive Summary

**AI Workforce Academy** is an enterprise AI-powered employee training, onboarding, and knowledge management platform designed for consulting companies with continuous trainee intake.

**Problem Statement:**
- Senior employees spend significant time answering repetitive training questions
- Organizational knowledge is scattered across multiple documents and individuals
- Onboarding is inconsistent and time-consuming
- Junior employees lack self-directed learning resources

**Solution:**
- Centralized AI-powered training assistant backed by company-approved knowledge base
- Personalized learning paths for different employee levels
- Automated assessments and progress tracking
- Efficient mentor escalation for complex questions
- Preserves organizational knowledge and reduces senior staff interruptions

### 1.2 Functional Requirements

#### A. TRAINEE / FRESHER PORTAL

**1.2.1 Personal Dashboard**
- Quick stats: Learning progress, assignments due, mentor messages
- Recent learning activity
- Next recommended modules
- Performance metrics

**1.2.2 AI Training Assistant**
- Natural language interface for asking questions
- Context-aware responses using company knowledge base
- Beginner to advanced difficulty levels
- Explanation modes: Concept, Example, Implementation, Deep Dive
- Source document citations
- Conversation history and bookmarks
- Export explanations as reference materials

**Supported Query Types:**
- "Explain [concept] for a beginner"
- "Show me a practical example of [topic]"
- "What are the step-by-step instructions to [task]?"
- "What's the difference between [X] and [Y]?"
- "Test my understanding of [topic]"
- "What should I learn next?"
- "Explain this document: [document_name]"

**1.2.3 Learning Paths & Modules**
- Assigned learning paths by role
- Hierarchical modules: Tracks → Modules → Lessons
- Completion tracking
- Time estimates
- Prerequisites management
- Progress visualization

**1.2.4 Document Library**
- Access approved company documents
- Filtered by role and permissions
- Full-text search
- Document preview
- Download available documents

**1.2.5 Assessments & Quizzes**
- Auto-generated quizzes on completed modules
- Multiple question types: MCQ, Short Answer, Scenario-based
- Instant feedback
- Retake capability
- Performance tracking

**1.2.6 Assignments**
- Practical assignments from mentors
- Submission with code/documents
- Status tracking: Assigned, In Progress, Submitted, Reviewed
- Mentor feedback
- Revision cycle support

**1.2.7 Learning Analytics (Trainee View)**
- Completion percentage
- Time spent learning
- Assessment scores
- Knowledge gaps identified
- Recommended next steps

**1.2.8 Mentor Support**
- Request help from assigned mentor
- Create support tickets
- Include question and conversation context
- Track response time
- Escalation priority levels

**1.2.9 Notifications**
- Module recommendations
- Assignment due dates
- Mentor responses
- Assessment available
- Achievement unlocked

**1.2.10 Personal Profile**
- Learning preferences
- Experience level
- Role and department
- Assigned mentor
- Learning goals
- Linked Microsoft account

#### B. SENIOR EMPLOYEE / MENTOR PORTAL

**1.2.11 Trainee Management**
- View assigned trainees
- Filter by team/department
- Contact information
- Current role and department
- Learning status at a glance

**1.2.12 Trainee Progress Monitoring**
- Overall progress percentage
- Module completion status
- Assessment scores and trends
- Time spent learning
- Identified knowledge gaps
- Comparison with peer averages

**1.2.13 Mentor Escalations**
- Incoming escalation requests with full context
- Original trainee question
- Relevant conversation history
- AI's attempted answer
- Retrieved document references
- Escalation reason

**1.2.14 Mentor Response**
- Answer complex questions
- Provide clarifications
- Assign follow-up assignments
- Provide written feedback
- Record learning outcomes

**1.2.15 Assignment Management**
- Create and assign practical exercises
- Review submitted assignments
- Provide detailed feedback
- Track trainee iterations
- Record evaluation

**1.2.16 Content Contribution**
- Submit approved training documents
- Document metadata (topic, level, tech stack)
- Versioning support
- Approval workflow

**1.2.17 Analytics Dashboard (Mentor View)**
- Trainee progress summary
- Performance trends
- Common knowledge gaps
- Escalation volume and types
- Mentor effectiveness metrics

#### C. ADMIN / HR / TRAINING MANAGER PORTAL

**1.2.18 Employee Management**
- Add/remove employees
- Role assignment: Trainee, Mentor, Admin
- Department assignment
- Client/tenant assignment (multi-client)
- Status: Active, On Leave, Inactive

**1.2.19 Mentor Assignment**
- Match trainees with mentors
- Manage mentor capacity
- Track mentor-trainee ratios
- Mentor availability calendar

**1.2.20 Trainee Onboarding**
- Automated onboarding workflow
- Assign initial learning paths
- Assign mentor
- Send welcome communications
- Track onboarding completion

**1.2.21 Training Module Management**
- Create/update training modules
- Organize by track and level
- Set prerequisites
- Link to documents
- Review module effectiveness

**1.2.22 Learning Path Management**
- Design learning paths for roles
- Sequence modules
- Set target completion times
- Manage path versions
- Assign paths to employees

**1.2.23 Document & Knowledge Management**
- Document upload (PDF, DOCX, TXT, Markdown)
- Metadata assignment
- Approval workflow
- Version control
- Deprecation and archival
- Multi-client/tenant isolation

**1.2.24 Document Approval Workflow**
- Submission review
- Approve/reject with comments
- Publish approved documents
- Track approval history

**1.2.25 Assessment Management**
- Create question banks
- Design assessments
- Set passing scores
- Review assessment effectiveness
- Analyze question difficulty

**1.2.26 System Analytics & Reporting**
- Platform usage statistics
- Learning effectiveness metrics
- Trainee completion rates
- Mentor workload analysis
- AI assistant quality metrics
- Escalation analysis
- Document utilization
- Identify training bottlenecks

**1.2.27 User Activity Auditing**
- Login/logout tracking
- Document access logs
- Question asked and answers provided
- Assignment submissions
- Approval workflows
- Configuration changes

**1.2.28 System Configuration**
- Feature flags
- AI model selection
- Embedding model configuration
- Rate limiting policies
- Session timeout settings
- Notification preferences

**1.2.29 Access Management**
- User role management
- Permission assignment
- Multi-tenancy controls
- Document access policies
- API access tokens

### 1.3 Non-Functional Requirements

**Performance:**
- API response time < 500ms (95th percentile)
- Document search < 1 second
- Embedding generation < 5 seconds per document
- Concurrent users: Initial 100, Scalable to 1000+

**Security:**
- Role-based access control (RBAC)
- Multi-tenancy data isolation
- Encryption in transit (HTTPS)
- Encryption at rest (database)
- Audit logging for sensitive operations
- Secure secret management (AWS Secrets Manager)
- Input validation and sanitization
- Protection against prompt injection attacks

**Reliability:**
- 99.5% uptime (after MVP)
- Database backup daily
- Disaster recovery plan
- Graceful degradation on service failures

**Scalability:**
- Horizontal scaling capability
- Database connection pooling
- Caching layer (Redis)
- Document storage on S3
- Asynchronous task processing

**Usability:**
- Intuitive role-based dashboards
- Mobile-responsive design
- Accessibility compliance (WCAG 2.1 AA)
- Clear error messages
- Loading and progress indicators

**Maintainability:**
- Modular architecture
- Comprehensive API documentation
- Type safety (Python, TypeScript)
- Automated testing
- CI/CD pipeline

---

## 2. SYSTEM ARCHITECTURE

### 2.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  │  Web Browser     │  │  Microsoft Teams │  │  Mobile Web      │
│  │  (Next.js)       │  │  (Teams App)     │  │  (Responsive)    │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘
│           │                     │                     │
└───────────┼─────────────────────┼─────────────────────┼───────────┘
            │                     │                     │
            └─────────────────────┼─────────────────────┘
                                  │
            ┌─────────────────────┴─────────────────────┐
            │                                           │
        ┌───▼────────────────────────────────────────┐  │
        │   GATEWAY / LOAD BALANCER (Optional AWS)   │  │
        └───┬────────────────────────────────────────┘  │
            │                                           │
        ┌───▼──────────────────────────────────────────────┐
        │          API LAYER (FastAPI Backend)             │
        ├─────────────────────────────────────────────────┤
        │  ┌─────────────────────────────────────────────┐ │
        │  │  Authentication & Authorization             │ │
        │  │  - Entra ID Integration                     │ │
        │  │  - JWT Token Management                     │ │
        │  │  - RBAC Enforcement                         │ │
        │  └─────────────────────────────────────────────┘ │
        │                                                   │
        │  ┌─────────────────────────────────────────────┐ │
        │  │  Domain APIs                                 │ │
        │  │  - /api/v1/auth          (Auth)             │ │
        │  │  - /api/v1/users         (User Mgmt)        │ │
        │  │  - /api/v1/trainees      (Trainee Portal)   │ │
        │  │  - /api/v1/mentors       (Mentor Portal)    │ │
        │  │  - /api/v1/admin         (Admin Portal)     │ │
        │  │  - /api/v1/chat          (AI Assistant)     │ │
        │  │  - /api/v1/documents     (Doc Management)   │ │
        │  │  - /api/v1/learning-paths (Learning)        │ │
        │  │  - /api/v1/assessments   (Assessments)      │ │
        │  │  - /api/v1/assignments   (Assignments)      │ │
        │  │  - /api/v1/progress      (Progress)         │ │
        │  │  - /api/v1/escalations   (Escalations)      │ │
        │  │  - /api/v1/analytics     (Analytics)        │ │
        │  └─────────────────────────────────────────────┘ │
        │                                                   │
        │  ┌─────────────────────────────────────────────┐ │
        │  │  Business Logic Layer                        │ │
        │  │  - User Services                            │ │
        │  │  - Learning Path Services                   │ │
        │  │  - Document Services                        │ │
        │  │  - Assessment Services                      │ │
        │  │  - AI Chat Services                         │ │
        │  │  - Analytics Services                       │ │
        │  └─────────────────────────────────────────────┘ │
        │                                                   │
        │  ┌─────────────────────────────────────────────┐ │
        │  │  AI & RAG Layer                              │ │
        │  │  - Chat Interface (LangChain)                │ │
        │  │  - Retrieval Pipeline                        │ │
        │  │  - LLM Integration (Bedrock)                 │ │
        │  │  - Embedding Pipeline                        │ │
        │  │  - Agent Orchestration (LangGraph)           │ │
        │  └─────────────────────────────────────────────┘ │
        │                                                   │
        │  ┌─────────────────────────────────────────────┐ │
        │  │  Data Access Layer (Repositories)            │ │
        │  │  - User Repository                          │ │
        │  │  - Document Repository                      │ │
        │  │  - Learning Path Repository                 │ │
        │  │  - Chat Repository                          │ │
        │  │  - Assessment Repository                    │ │
        │  └─────────────────────────────────────────────┘ │
        │                                                   │
        └───┬──────────────────────────────────────────────┘
            │
        ┌───▼──────────────────────────────────────────┐
        │      DATA LAYER                              │
        ├───────────────────────────────────────────────┤
        │  ┌──────────────────────────────────────────┐ │
        │  │  PostgreSQL Database (Local/RDS Cloud)   │ │
        │  │  - Relational Data                       │ │
        │  │  - User Profiles                         │ │
        │  │  - Learning Paths & Progress             │ │
        │  │  - Assessments & Scores                  │ │
        │  │  - Assignments                           │ │
        │  │  - Chat Sessions & Messages              │ │
        │  │  - Audit Logs                            │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        │  ┌──────────────────────────────────────────┐ │
        │  │  pgvector (PostgreSQL Extension)         │ │
        │  │  - Document embeddings                   │ │
        │  │  - Similarity search                     │ │
        │  │  - RAG context retrieval                 │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        │  ┌──────────────────────────────────────────┐ │
        │  │  Redis Cache (Caching Layer)             │ │
        │  │  - Session cache                         │ │
        │  │  - Query cache                           │ │
        │  │  - Rate limiting                         │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        │  ┌──────────────────────────────────────────┐ │
        │  │  AWS S3 (Document Storage)               │ │
        │  │  - Document files (PDF, DOCX, etc)       │ │
        │  │  - Extracted text                        │ │
        │  │  - User uploads                          │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        └───┬──────────────────────────────────────────┘
            │
        ┌───▼──────────────────────────────────────────┐
        │      EXTERNAL SERVICES LAYER                │
        ├───────────────────────────────────────────────┤
        │  ┌──────────────────────────────────────────┐ │
        │  │  AWS Bedrock                             │ │
        │  │  - LLM Inference (Claude)                │ │
        │  │  - Embeddings Generation                 │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        │  ┌──────────────────────────────────────────┐ │
        │  │  Microsoft Entra ID                      │ │
        │  │  - User Authentication                   │ │
        │  │  - Directory Integration                 │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        │  ┌──────────────────────────────────────────┐ │
        │  │  AWS CloudWatch                          │ │
        │  │  - Logging                               │ │
        │  │  - Monitoring                            │ │
        │  │  - Alerting                              │ │
        │  └──────────────────────────────────────────┘ │
        │                                               │
        └───────────────────────────────────────────────┘
```

### 2.2 Component Architecture

#### **Frontend (Next.js React Application)**
- **Purpose**: User-facing web interface
- **Responsibilities**: 
  - Render role-specific dashboards
  - Collect user input
  - Display AI responses
  - Manage client-side state
  - Handle authentication redirects
- **Technologies**: Next.js 15, React 19, TypeScript, Tailwind CSS
- **Key Files**:
  - `frontend/src/app/` - Next.js pages and routes
  - `frontend/src/components/` - Reusable UI components
  - `frontend/src/services/` - API client services
  - `frontend/src/types/` - TypeScript type definitions

#### **Backend API (FastAPI)**
- **Purpose**: Business logic and data management
- **Responsibilities**:
  - Request validation and authentication
  - Business logic execution
  - Database operations
  - AI/RAG integration
  - Multi-tenancy enforcement
- **Technologies**: FastAPI, Pydantic, SQLAlchemy, Python
- **Key Layers**:
  - `app/api/v1/` - API endpoints organized by domain
  - `app/services/` - Business logic
  - `app/repositories/` - Data access
  - `app/models/` - SQLAlchemy ORM models
  - `app/schemas/` - Pydantic request/response schemas
  - `app/core/` - Configuration and logging

#### **RAG & AI Pipeline**
- **Purpose**: Retrieve and generate contextual responses
- **Components**:
  - **Document Ingestion**: Extract, chunk, embed documents
  - **Vector Store**: Store embeddings in pgvector
  - **Retrieval**: Permission-aware document retrieval
  - **LLM Interface**: Bedrock API integration
  - **Agent Orchestration**: LangGraph workflows
- **Key Files**:
  - `app/rag/` - Retrieval pipeline
  - `app/agents/` - LangGraph agent definitions
  - `app/llm/` - Bedrock integration

#### **Database (PostgreSQL + pgvector)**
- **Purpose**: Persistent data storage
- **Components**:
  - **Relational Tables**: Users, roles, learning paths, assignments, etc.
  - **Vector Store**: Document embeddings in pgvector
  - **Audit Log**: All sensitive operations logged
- **Technologies**: PostgreSQL 15, pgvector extension, Alembic migrations

#### **Cache Layer (Redis)**
- **Purpose**: Improve performance and reduce database load
- **Use Cases**:
  - Session caching
  - Query result caching
  - Rate limiting
  - Real-time features (future)

#### **Document Storage (S3)**
- **Purpose**: Scalable file storage
- **Contents**:
  - Uploaded documents (PDF, DOCX, TXT, Markdown)
  - Extracted text
  - Processing artifacts

#### **External Services**
- **AWS Bedrock**: Claude models for LLM inference and embeddings
- **Microsoft Entra ID**: Enterprise authentication
- **AWS CloudWatch**: Logging and monitoring

### 2.3 Data Flow Diagrams

**Diagram A: Trainee Asking an AI Question**

```
┌──────────────┐
│  Trainee Web │
│   Browser    │
└──────┬───────┘
       │ 1. User types question
       ▼
┌────────────────────────────┐
│  Frontend (Next.js)        │
│  - Collect input           │
│  - Display loading state   │
└──────┬────────────────────┘
       │ 2. POST /api/v1/chat
       ▼
┌────────────────────────────┐
│  FastAPI Backend           │
│  - Validate request        │
│  - Check authentication    │
│  - Verify permissions      │
└──────┬────────────────────┘
       │ 3. Create chat session
       ▼
┌────────────────────────────┐
│  Chat Service Layer        │
│  - Save message history    │
│  - Identify question type  │
└──────┬────────────────────┘
       │ 4. Retrieve relevant docs
       ▼
┌────────────────────────────┐
│  RAG Pipeline              │
│  - Generate question embed │
│  - Query pgvector (top-k)  │
│  - Filter by permissions   │
│  - Rank results            │
└──────┬────────────────────┘
       │ 5. Retrieved documents
       ▼
┌────────────────────────────┐
│  Agent Orchestration       │
│  (LangGraph)               │
│  - Decide response type    │
│  - Format context          │
│  - Build prompt            │
└──────┬────────────────────┘
       │ 6. Invoke LLM
       ▼
┌────────────────────────────┐
│  AWS Bedrock               │
│  - Claude Model            │
│  - Generate response       │
│  - Process tokens          │
└──────┬────────────────────┘
       │ 7. Response + citations
       ▼
┌────────────────────────────┐
│  Post-Processing           │
│  - Format response         │
│  - Add source references   │
│  - Save to database        │
│  - Log interaction         │
└──────┬────────────────────┘
       │ 8. JSON response
       ▼
┌────────────────────────────┐
│  Frontend (Next.js)        │
│  - Display response        │
│  - Show citations          │
│  - Allow follow-up         │
└────────────────────────────┘
```

**Diagram B: Document Ingestion Workflow**

```
┌──────────────────────┐
│  Admin Portal        │
│  Upload Document     │
└──────┬───────────────┘
       │ 1. Select file
       ▼
┌──────────────────────────────────┐
│  File Validation                 │
│  - Check type (PDF/DOCX/etc)     │
│  - Verify file size              │
│  - Scan for security threats     │
└──────┬───────────────────────────┘
       │ 2. File valid
       ▼
┌──────────────────────────────────┐
│  AWS S3 Upload                   │
│  - Store original file           │
│  - Generate signed URL           │
└──────┬───────────────────────────┘
       │ 3. File stored
       ▼
┌──────────────────────────────────┐
│  Document Metadata               │
│  - Create record in DB           │
│  - Set approval status (pending) │
│  - Assign permissions            │
└──────┬───────────────────────────┘
       │ 4. Document pending approval
       ▼
┌──────────────────────────────────┐
│  Admin Approval Workflow         │
│  - Review metadata               │
│  - Preview content               │
│  - Approve or reject             │
└──────┬───────────────────────────┘
       │ 5. Document approved
       ▼
┌──────────────────────────────────┐
│  Text Extraction                 │
│  - Parse document format         │
│  - Extract text content          │
│  - Clean and normalize           │
└──────┬───────────────────────────┘
       │ 6. Extracted text
       ▼
┌──────────────────────────────────┐
│  Chunking Strategy               │
│  - Split into semantic chunks    │
│  - Preserve context              │
│  - Create chunk metadata         │
└──────┬───────────────────────────┘
       │ 7. Document chunks
       ▼
┌──────────────────────────────────┐
│  Embedding Generation            │
│  - Call Bedrock Embeddings API   │
│  - Generate vector (1536-dim)    │
│  - Handle batch processing       │
└──────┬───────────────────────────┘
       │ 8. Embeddings generated
       ▼
┌──────────────────────────────────┐
│  Vector Storage (pgvector)       │
│  - Store embeddings in PG        │
│  - Create search indices         │
│  - Link to document metadata     │
└──────┬───────────────────────────┘
       │ 9. Ready for retrieval
       ▼
┌──────────────────────────────────┐
│  Admin Sees                      │
│  - Document now in knowledge base│
│  - Ready for AI retrieval        │
└──────────────────────────────────┘
```

---

## 3. DATABASE DESIGN (ER DIAGRAM)

### 3.1 Entity Relationships Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER MANAGEMENT ENTITIES                     │
└─────────────────────────────────────────────────────────────────┘

                    ┌──────────────┐
                    │    users     │
                    ├──────────────┤
                    │ id (PK)      │
                    │ email        │
                    │ name         │
                    │ role_id (FK) │◄─────┐
                    │ dept_id (FK) │      │
                    │ tenant_id    │      │
                    │ created_at   │      │
                    │ updated_at   │      │
                    └──────────────┘      │
                           ▲             │
                           │             │
                ┌──────────┴──────────┐  │
                │                    │  │
        ┌─────────────┐      ┌──────────────────┐
        │  roles      │      │   departments    │
        ├─────────────┤      ├──────────────────┤
        │ id (PK)     │      │ id (PK)          │
        │ name        │      │ name             │
        │ description │      │ description      │
        └─────────────┘      └──────────────────┘
                                      ▲
                                      │
                        ┌─────────────┴──────────┐
                        │                        │
                 ┌────────────────┐    ┌──────────────────┐
                 │ role_permissions
                 │                │    │   mentor_        │
                 │ role_id (FK)   │    │   assignments    │
                 │ resource       │    ├──────────────────┤
                 │ action         │    │ id (PK)          │
                 └────────────────┘    │ mentor_id (FK)   │
                                       │ trainee_id (FK)  │
                                       │ assigned_date    │
                                       │ status           │
                                       └──────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                 LEARNING ENTITIES                               │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────┐
    │ learning_paths   │
    ├──────────────────┤
    │ id (PK)          │
    │ name             │
    │ description      │
    │ target_role      │
    │ level            │
    │ created_by (FK)  │
    │ created_at       │
    └────────┬─────────┘
             │ 1:N
             │
    ┌────────▼────────────────────┐
    │ learning_path_modules        │
    ├──────────────────────────────┤
    │ learning_path_id (FK) [PK]   │
    │ module_id (FK) [PK]          │
    │ order_index                  │
    │ is_prerequisite              │
    └────────┬─────────────────────┘
             │
             ▼
    ┌──────────────────┐
    │ training_modules │
    ├──────────────────┤
    │ id (PK)          │
    │ name             │
    │ description      │
    │ content_summary  │
    │ level (100-500)  │
    │ duration_min     │
    │ created_at       │
    └──────────────────┘


    ┌──────────────────────────┐
    │  employee_learning_      │
    │  progress                │
    ├──────────────────────────┤
    │ id (PK)                  │
    │ user_id (FK)             │
    │ learning_path_id (FK)    │
    │ module_id (FK)           │
    │ status (started, done)   │
    │ completion_pct (0-100)   │
    │ started_at               │
    │ completed_at             │
    └──────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                  DOCUMENT ENTITIES                              │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────┐
    │   documents      │
    ├──────────────────┤
    │ id (PK)          │
    │ name             │
    │ type             │
    │ size             │
    │ s3_key           │
    │ uploaded_by (FK) │
    │ approval_status  │
    │ approved_by (FK) │
    │ technology_tag   │
    │ module_id (FK)   │
    │ tenant_id        │
    │ created_at       │
    │ updated_at       │
    └────────┬─────────┘
             │ 1:N
             │
    ┌────────▼──────────────┐
    │  document_chunks      │
    ├───────────────────────┤
    │ id (PK)               │
    │ document_id (FK)      │
    │ chunk_index           │
    │ content (text)        │
    │ embedding (vector)    │
    │ chunk_start_char      │
    │ chunk_end_char        │
    └───────────────────────┘

    ┌──────────────────────────┐
    │ document_permissions     │
    ├──────────────────────────┤
    │ id (PK)                  │
    │ document_id (FK)         │
    │ role_id (FK)             │
    │ permission_level         │
    │ (view, download, edit)   │
    └──────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                 AI & CHAT ENTITIES                              │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────┐
    │  chat_sessions   │
    ├──────────────────┤
    │ id (PK)          │
    │ user_id (FK)     │
    │ title            │
    │ created_at       │
    │ updated_at       │
    └────────┬─────────┘
             │ 1:N
             │
    ┌────────▼──────────────┐
    │  chat_messages        │
    ├───────────────────────┤
    │ id (PK)               │
    │ session_id (FK)       │
    │ user_id (FK)          │
    │ message_type (Q/A)    │
    │ content               │
    │ message_embedding     │
    │ created_at            │
    └───────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│              ASSESSMENT & ASSIGNMENT ENTITIES                   │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────┐
    │  assessments     │
    ├──────────────────┤
    │ id (PK)          │
    │ module_id (FK)   │
    │ name             │
    │ passing_score    │
    │ total_points     │
    │ created_by (FK)  │
    └────────┬─────────┘
             │ 1:N
             │
    ┌────────▼────────────────┐
    │  assessment_questions    │
    ├──────────────────────────┤
    │ id (PK)                  │
    │ assessment_id (FK)       │
    │ question_text            │
    │ question_type (MCQ/etc)  │
    │ correct_answer           │
    │ points                   │
    └──────────────────────────┘

    ┌────────────────────────────┐
    │  assessment_submissions     │
    ├────────────────────────────┤
    │ id (PK)                    │
    │ assessment_id (FK)         │
    │ user_id (FK)               │
    │ score                      │
    │ status (pending, passed)   │
    │ submitted_at               │
    │ reviewed_at                │
    └────────────────────────────┘

    ┌──────────────────┐
    │  assignments     │
    ├──────────────────┤
    │ id (PK)          │
    │ created_by (FK)  │
    │ assigned_to (FK) │
    │ title            │
    │ description      │
    │ due_date         │
    │ status           │
    │ created_at       │
    └────────┬─────────┘
             │ 1:N
             │
    ┌────────▼─────────────────┐
    │  assignment_submissions   │
    ├───────────────────────────┤
    │ id (PK)                   │
    │ assignment_id (FK)        │
    │ user_id (FK)              │
    │ submission_text           │
    │ file_attachments          │
    │ submitted_at              │
    │ reviewed_at               │
    │ reviewer_feedback         │
    │ reviewer_id (FK)          │
    └───────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│          ESCALATION & SUPPORT ENTITIES                          │
└─────────────────────────────────────────────────────────────────┘

    ┌────────────────────────┐
    │  mentor_escalations    │
    ├────────────────────────┤
    │ id (PK)                │
    │ trainee_id (FK)        │
    │ mentor_id (FK)         │
    │ original_question      │
    │ ai_response            │
    │ retrieved_docs (array) │
    │ escalation_reason      │
    │ mentor_response        │
    │ status (open, closed)  │
    │ created_at             │
    │ resolved_at            │
    └────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│          AUDIT & SYSTEM ENTITIES                                │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────────────┐
    │  audit_logs              │
    ├──────────────────────────┤
    │ id (PK)                  │
    │ user_id (FK)             │
    │ action (create/update)   │
    │ resource_type            │
    │ resource_id              │
    │ old_values (JSON)        │
    │ new_values (JSON)        │
    │ timestamp                │
    │ ip_address               │
    └──────────────────────────┘

    ┌────────────────────────┐
    │  notifications         │
    ├────────────────────────┤
    │ id (PK)                │
    │ user_id (FK)           │
    │ type (assignment, etc) │
    │ title                  │
    │ message                │
    │ is_read                │
    │ created_at             │
    └────────────────────────┘
```

### 3.2 Key Database Design Principles

**Normalization**: Third Normal Form (3NF)
- Eliminates data redundancy
- Maintains referential integrity
- Supports efficient queries

**Indexing Strategy**:
- Primary keys on all tables
- Foreign key indexes for joins
- Text search indexes on `documents.name`
- Vector similarity indexes on `document_chunks.embedding`

**Multi-tenancy Isolation**:
- `tenant_id` on user-visible tables
- Database-level row filtering
- Separate indexes per tenant (future optimization)

**Audit & Compliance**:
- `audit_logs` table for sensitive operations
- `created_at`, `updated_at` timestamps
- User ID tracking for all changes

**Performance Optimization**:
- Connection pooling (pgBouncer)
- Query optimization for common patterns
- Redis caching for frequently accessed data

---

## 4. API SPECIFICATION

### 4.1 API Overview

**Base URL**: `https://api.aiworkforceacademy.com` (production)  
**Local Dev**: `http://localhost:8000`  
**API Version**: `v1`

**Authentication**: JWT Bearer Token  
**Content-Type**: `application/json`

### 4.2 API Domains & Key Endpoints

#### **A. AUTHENTICATION** (`/api/v1/auth`)

```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh-token
POST   /api/v1/auth/logout
POST   /api/v1/auth/entra-callback
GET    /api/v1/auth/me
```

#### **B. USER MANAGEMENT** (`/api/v1/users`)

```
GET    /api/v1/users              (Admin only)
GET    /api/v1/users/{id}
PUT    /api/v1/users/{id}
DELETE /api/v1/users/{id}         (Admin only)
GET    /api/v1/users/me/profile
PUT    /api/v1/users/me/profile
```

#### **C. TRAINEE PORTAL** (`/api/v1/trainees`)

```
GET    /api/v1/trainees/dashboard
GET    /api/v1/trainees/learning-paths
GET    /api/v1/trainees/progress
GET    /api/v1/trainees/documents
GET    /api/v1/trainees/assignments
GET    /api/v1/trainees/assessments
POST   /api/v1/trainees/mentor-request
```

#### **D. MENTOR PORTAL** (`/api/v1/mentors`)

```
GET    /api/v1/mentors/dashboard
GET    /api/v1/mentors/my-trainees
GET    /api/v1/mentors/escalations
GET    /api/v1/mentors/escalations/{id}
POST   /api/v1/mentors/escalations/{id}/respond
GET    /api/v1/mentors/analytics
```

#### **E. ADMIN PORTAL** (`/api/v1/admin`)

```
GET    /api/v1/admin/users
POST   /api/v1/admin/users
PUT    /api/v1/admin/users/{id}
DELETE /api/v1/admin/users/{id}
GET    /api/v1/admin/learning-paths
POST   /api/v1/admin/learning-paths
PUT    /api/v1/admin/learning-paths/{id}
GET    /api/v1/admin/documents
POST   /api/v1/admin/documents/upload
PUT    /api/v1/admin/documents/{id}/approve
GET    /api/v1/admin/analytics
GET    /api/v1/admin/audit-logs
```

#### **F. AI CHAT** (`/api/v1/chat`)

```
POST   /api/v1/chat/sessions
GET    /api/v1/chat/sessions/{session_id}
POST   /api/v1/chat/sessions/{session_id}/messages
GET    /api/v1/chat/sessions/{session_id}/messages
POST   /api/v1/chat/escalate/{message_id}
```

#### **G. DOCUMENTS** (`/api/v1/documents`)

```
GET    /api/v1/documents
GET    /api/v1/documents/{id}
POST   /api/v1/documents/upload
PUT    /api/v1/documents/{id}/metadata
GET    /api/v1/documents/{id}/preview
DELETE /api/v1/documents/{id}
```

#### **H. LEARNING PATHS** (`/api/v1/learning-paths`)

```
GET    /api/v1/learning-paths
GET    /api/v1/learning-paths/{id}
POST   /api/v1/learning-paths
PUT    /api/v1/learning-paths/{id}
GET    /api/v1/learning-paths/{id}/modules
```

#### **I. ASSESSMENTS** (`/api/v1/assessments`)

```
GET    /api/v1/assessments
GET    /api/v1/assessments/{id}
POST   /api/v1/assessments/{id}/submit
GET    /api/v1/assessments/{id}/results
```

#### **J. ASSIGNMENTS** (`/api/v1/assignments`)

```
GET    /api/v1/assignments
GET    /api/v1/assignments/{id}
POST   /api/v1/assignments/{id}/submit
GET    /api/v1/assignments/{id}/submissions
PUT    /api/v1/assignments/{id}/submissions/{sub_id}
```

#### **K. ANALYTICS** (`/api/v1/analytics`)

```
GET    /api/v1/analytics/learning-metrics
GET    /api/v1/analytics/trainee-progress
GET    /api/v1/analytics/ai-metrics
GET    /api/v1/analytics/document-usage
GET    /api/v1/analytics/escalation-trends
```

### 4.3 Example API Specifications

**Example 1: Chat Endpoint**

```
POST /api/v1/chat/sessions/{session_id}/messages

Request:
{
  "content": "Explain Docker for a beginner with examples",
  "difficulty_level": "beginner",
  "conversation_mode": "explanation"
}

Response (200):
{
  "message_id": "msg_12345",
  "user_message": "Explain Docker for a beginner with examples",
  "ai_response": {
    "content": "Docker is a containerization technology...",
    "source_references": [
      {
        "document_name": "Docker_Introduction.pdf",
        "chunk_id": "chunk_456",
        "relevance_score": 0.95
      }
    ],
    "follow_up_suggestions": [
      "How do I install Docker?",
      "What is a Docker image?"
    ]
  },
  "created_at": "2024-12-02T10:30:00Z"
}

Error (401):
{
  "error": "Unauthorized",
  "message": "Invalid or expired token"
}

Error (403):
{
  "error": "Forbidden",
  "message": "Insufficient permissions for this action"
}
```

**Example 2: Document Upload Endpoint**

```
POST /api/v1/admin/documents/upload

Request (multipart/form-data):
{
  "file": <binary>,
  "name": "Python_Best_Practices.pdf",
  "document_type": "pdf",
  "technology": "Python",
  "module_id": "mod_789",
  "access_level": "public"
}

Response (201):
{
  "document_id": "doc_111",
  "name": "Python_Best_Practices.pdf",
  "status": "pending_approval",
  "uploaded_at": "2024-12-02T10:00:00Z",
  "approval_required": true
}
```

---

## 5. RAG & AI AGENT WORKFLOW

### 5.1 RAG Pipeline Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    RAG PIPELINE                            │
└────────────────────────────────────────────────────────────┘

PHASE 1: DOCUMENT INGESTION
─────────────────────────────

Document Upload
    │
    ▼
File Validation
    ├─ Type check (PDF, DOCX, TXT, Markdown)
    ├─ Size check (max 50MB per document)
    └─ Security scan (no malware)
    │
    ▼
S3 Storage
    │ Store original file
    │
    ▼
Database Record Creation
    ├─ Document metadata
    ├─ Approval status: PENDING
    └─ Permissions: Empty (not searchable)


PHASE 2: DOCUMENT PROCESSING (AFTER APPROVAL)
──────────────────────────────────────────────

Admin Approval Workflow
    │
    ▼
Text Extraction
    ├─ PDF → Text (PyPDF2 or pdfplumber)
    ├─ DOCX → Text (python-docx)
    ├─ TXT → Text (direct read)
    └─ Markdown → Text (direct read)
    │
    ▼
Text Cleaning & Normalization
    ├─ Remove extra whitespace
    ├─ Fix encoding issues
    ├─ Normalize formatting
    └─ Remove headers/footers (if needed)
    │
    ▼
Document Chunking
    ├─ Strategy: Semantic chunks (300-500 tokens)
    ├─ Overlap: 50 tokens between chunks
    ├─ Preserve context
    └─ Create chunk metadata
    │
    ▼
Embedding Generation
    ├─ Call AWS Bedrock API
    ├─ Model: Titan Embeddings V2
    ├─ Dimension: 1024 (or 1536 for Claude)
    └─ Batch processing for efficiency
    │
    ▼
Vector Storage (pgvector)
    ├─ Store embeddings
    ├─ Create similarity indices
    ├─ Link to source document
    └─ Set as SEARCHABLE


PHASE 3: RETRIEVAL (DURING CHAT)
─────────────────────────────────

User Question
    │
    ▼
Permission Check
    ├─ Identify authenticated user
    ├─ Get user role & tenant
    └─ Identify accessible documents
    │
    ▼
Question Embedding
    ├─ Embed user question (same model as docs)
    ├─ Store temporarily for caching
    └─ 1536-dimensional vector
    │
    ▼
Semantic Search (Similarity Search)
    ├─ Query: pgvector with cosine similarity
    ├─ Top-K retrieval: k=5-10
    ├─ Score threshold: 0.75
    └─ Filter by permissions
    │
    ▼
Document Re-ranking
    ├─ Score by relevance
    ├─ Filter by access permissions
    ├─ Sort by confidence
    └─ Select top 3-5 chunks
    │
    ▼
Context Assembly
    ├─ Combine top chunks
    ├─ Add source references
    ├─ Format for LLM
    └─ Max context tokens: 2000
    │
    ▼
LLM Prompt Generation
    ├─ System prompt (role definition)
    ├─ User question
    ├─ Retrieved context
    ├─ Chat history (last 5 turns)
    └─ Format instructions


PHASE 4: RESPONSE GENERATION
────────────────────────────

LLM Inference (AWS Bedrock)
    │
    ├─ Model: Claude 3 Sonnet
    ├─ Temperature: 0.7
    ├─ Max tokens: 2000
    └─ Stream: Yes (for UX)
    │
    ▼
Response Post-Processing
    ├─ Extract markdown formatting
    ├─ Validate grounding (check sources)
    ├─ Add source citations
    ├─ Detect hallucinations
    └─ Format for frontend
    │
    ▼
Database Logging
    ├─ Save message pair
    ├─ Save retrieved context
    ├─ Save response quality metrics
    └─ Track token usage
    │
    ▼
Response to User
    ├─ Streamed response
    ├─ Visible citations
    ├─ Follow-up suggestions
    └─ Escalation option


PHASE 5: ESCALATION PATH
────────────────────────

Confidence Check
    │
    ├─ If confidence < threshold (0.6)
    │  │
    │  └─ Create escalation ticket
    │
    └─ If confidence >= threshold
        │
        └─ Normal response
        │
        ▼
   Escalation Ticket
        ├─ Question
        ├─ Attempted response
        ├─ Confidence score
        ├─ Retrieved documents
        └─ Assigned to: Trainee's mentor
```

### 5.2 AI Agent Workflow (LangGraph)

```
┌─────────────────────────────────────────────────────────┐
│          AI AGENT STATE MACHINE (LangGraph)            │
└─────────────────────────────────────────────────────────┘

Initial State
    │ User submits: "Explain [topic]"
    ▼
┌─────────────────────────────────────────────┐
│ ANALYZE: Classify Question Type             │
├─────────────────────────────────────────────┤
│ Tools: question_classifier_tool              │
│ Determine: Concept | Example | HowTo |      │
│          Comparison | Assessment | Help     │
└──────┬──────────────────────────────────────┘
       │ Question classified
       ▼
┌──────────────────────────────────────────────┐
│ RETRIEVE: Get Relevant Knowledge            │
├──────────────────────────────────────────────┤
│ Tools: search_company_knowledge              │
│ Output: Top 5 relevant document chunks      │
│         with relevance scores               │
│ Filter: By user permissions                 │
└──────┬───────────────────────────────────────┘
       │ Documents retrieved
       ▼
┌──────────────────────────────────────────────┐
│ DECIDE: Determine Response Strategy         │
├──────────────────────────────────────────────┤
│ Check retrieved documents                    │
│ If sufficient knowledge:                    │
│   └─ GENERATE response                       │
│ Else:                                       │
│   └─ ESCALATE to mentor                      │
│                                              │
│ Check if question needs examples:            │
│   └─ Call tool: generate_practical_example   │
│ Check if assessment needed:                 │
│   └─ Trigger tool: generate_quiz             │
└──────┬───────────────────────────────────────┘
       │ Strategy decided
       ▼
┌────────────────┐    or    ┌──────────────────┐
│ BRANCH A:      │          │ BRANCH B:        │
│ GENERATE       │          │ ESCALATE         │
└────────┬───────┘          └────────┬─────────┘
         │                           │
         ▼                           ▼
    Call Claude              Create escalation
    Model via                request with:
    Bedrock                  - Question
    Format:                  - Attempted response
    - Explanation            - Confidence: Low
    - Examples              - Assign to: Mentor
    - Implementation
    - Follow-up              Ticket: PENDING
    suggestions              Wait: Mentor response
         │                           │
         ▼                           ▼
    ┌────────────────────────────────────────┐
    │ RESPONSE FORMATTING                    │
    ├────────────────────────────────────────┤
    │ - Add markdown formatting              │
    │ - Insert source citations              │
    │ - Include follow-up suggestions        │
    │ - Recommend next modules               │
    │ - Format for chat UI                   │
    └────────┬─────────────────────────────────┘
             │
             ▼
    ┌────────────────────────────────────────┐
    │ LOG & ANALYZE                          │
    ├────────────────────────────────────────┤
    │ - Save conversation turn               │
    │ - Log retrieved documents              │
    │ - Track engagement metrics             │
    │ - Update learning progress             │
    │ - Measure response quality             │
    │ - Identify training gaps               │
    └────────┬─────────────────────────────────┘
             │
             ▼
    ┌────────────────────────────────────────┐
    │ RESPONSE TO USER                       │
    ├────────────────────────────────────────┤
    │ - Stream response in real-time         │
    │ - Display citations                    │
    │ - Show follow-up options               │
    │ - Provide escalation button (if unsure)│
    │ - Allow feedback (helpful/unhelpful)   │
    └────────────────────────────────────────┘
```

### 5.3 Tool Definitions for AI Agents

```python
Tools available to AI Agent:

1. search_company_knowledge(query: str, top_k: int = 5)
   - Retrieves relevant documents from knowledge base
   - Filters by user permissions
   - Returns: [chunk1, chunk2, ...] with scores

2. get_training_module(module_id: str)
   - Fetches module content and metadata
   - Returns: {name, description, duration, ...}

3. get_employee_learning_path(user_id: str)
   - Gets assigned learning path for trainee
   - Returns: [module1, module2, ...]

4. get_learning_progress(user_id: str)
   - Fetches trainee's current progress
   - Returns: {completed_modules, scores, ...}

5. generate_assignment(topic: str, difficulty: str, user_id: str)
   - Creates practical assignment
   - Returns: {assignment_text, instructions, ...}

6. generate_quiz(topic: str, num_questions: int = 5)
   - Creates quiz questions on topic
   - Returns: [{question, options, answer}, ...]

7. evaluate_answer(question: str, user_answer: str, correct_answer: str)
   - Evaluates trainee's answer
   - Returns: {is_correct, feedback, score}

8. create_mentor_escalation(question: str, context: str, reason: str)
   - Creates escalation ticket
   - Assigns to trainee's mentor
   - Returns: {escalation_id, status}

9. recommend_next_module(user_id: str)
   - Based on progress and gaps
   - Returns: {module_id, reason}

10. check_hallucination(response: str, source_docs: [])
    - Verifies response is grounded in sources
    - Returns: {is_grounded, issues: []}
```

---

## 6. SECURITY & AUTHORIZATION MODEL

### 6.1 Authentication Flow

```
┌─────────────────────────────────────────────────────────┐
│          AUTHENTICATION FLOW                            │
└─────────────────────────────────────────────────────────┘

OPTION A: MICROSOFT ENTRA ID (Production)
──────────────────────────────────────────

User clicks "Login"
    │
    ▼
Frontend redirects to:
Microsoft Entra ID login page
    │
    ▼
User authenticates with:
├─ Email + Password (MFA enabled)
├─ SAML token
└─ Other Entra ID methods
    │
    ▼
Entra ID redirects to callback:
/auth/entra-callback?code=...
    │
    ▼
Backend exchanges code for token:
├─ Call Entra ID token endpoint
├─ Verify signature
└─ Extract user info
    │
    ▼
Upsert user in database:
├─ Create if new
├─ Update if exists
└─ Sync role from Entra ID group
    │
    ▼
Generate JWT token:
├─ User ID
├─ Role
├─ Tenant ID
├─ Permissions
└─ Expiry: 1 hour
    │
    ▼
Return token to frontend:
{
  "access_token": "eyJhbGc...",
  "token_type": "Bearer",
  "expires_in": 3600
}
    │
    ▼
Frontend stores token (HttpOnly Cookie)
    │
    ▼
User authenticated ✓


OPTION B: DEVELOPMENT MODE (Local Testing)
───────────────────────────────────────────

User enters email:
    │
    ▼
Backend creates dev account:
├─ Email: user@dev.local
├─ Role: Randomly assigned (Trainee/Mentor/Admin)
└─ Tenant: Default tenant
    │
    ▼
Generate development JWT:
├─ User ID: dev_12345
├─ Role: trainee
├─ Tenant: default
└─ Expiry: 24 hours
    │
    ▼
Return token to frontend
    │
    ▼
User can test platform ✓

⚠️ WARNING: DO NOT USE IN PRODUCTION
```

### 6.2 Authorization & RBAC Model

```
┌────────────────────────────────────────────────────────┐
│        ROLE-BASED ACCESS CONTROL (RBAC)               │
└────────────────────────────────────────────────────────┘

ROLES:
─────

1. TRAINEE (Fresher / Junior Employee)
   Permissions:
   ├─ Read: Own profile
   ├─ Read: Assigned learning paths
   ├─ Read: Accessible documents
   ├─ Create: Chat messages
   ├─ Read: Own assessments & scores
   ├─ Create: Assignment submissions
   ├─ Create: Mentor support requests
   └─ Read: Own escalations

   Restrictions:
   ├─ Cannot modify documents
   ├─ Cannot create learning paths
   ├─ Cannot approve documents
   ├─ Cannot create new users
   └─ Cannot view other trainees' progress


2. MENTOR (Senior Employee)
   Permissions:
   ├─ Read: Assigned trainees
   ├─ Read: Trainee progress
   ├─ Read: Trainee assessments & scores
   ├─ Create: Assignment feedback
   ├─ Create: Learning recommendations
   ├─ Respond: Escalations
   ├─ Upload: Approved documents
   ├─ Read: Team analytics
   └─ Create: Mentor escalations

   Restrictions:
   ├─ Cannot delete users
   ├─ Cannot approve documents (admin only)
   ├─ Cannot modify other mentor's assignments
   └─ Cannot view other mentor's trainees


3. ADMIN (HR / Training Manager)
   Permissions:
   ├─ Create/Read/Update/Delete: Users
   ├─ Create/Read/Update/Delete: Learning paths
   ├─ Upload/Approve: Documents
   ├─ Create/Update: Assessments
   ├─ Read: All analytics
   ├─ Access: Audit logs
   ├─ Manage: Feature flags
   ├─ Configure: System settings
   └─ Read: All escalations

   Restrictions:
   ├─ Cannot delete audit logs
   └─ Sensitive actions logged


RESOURCE-LEVEL AUTHORIZATION
────────────────────────────

Document Access:
├─ TRAINEE can READ approved docs assigned to their role
├─ MENTOR can READ docs + UPLOAD new docs
├─ ADMIN can READ/WRITE/DELETE all docs

Learning Path Access:
├─ TRAINEE can READ assigned paths
├─ MENTOR can READ paths for assigned trainees
├─ ADMIN can READ/WRITE/DELETE all paths

Escalation Access:
├─ TRAINEE can READ own escalations
├─ MENTOR can READ assigned trainees' escalations
├─ ADMIN can READ all escalations

Chat Access:
├─ TRAINEE can READ/CREATE own chat sessions
├─ MENTOR can READ trainee's chat (if escalated)
├─ ADMIN can READ all chats (audit only)


MULTI-TENANCY AUTHORIZATION
────────────────────────────

Principle: User can only access resources in their tenant

Enforcement:
├─ TENANT_ID on all user-visible tables
├─ Query filters: WHERE tenant_id = user.tenant_id
├─ Check before returning any resource
├─ Document-level tenant isolation
└─ Cross-tenant access logs (audit)

Violation Response:
├─ 403 Forbidden
├─ Log attempt
└─ Alert admin (if repeated)
```

### 6.3 Multi-Tenancy Data Isolation

```
┌──────────────────────────────────────────────────────┐
│      MULTI-TENANCY IMPLEMENTATION                   │
└──────────────────────────────────────────────────────┘

Scenario: Company A and Company B both use the platform

User Journey:
─────────────

Company A Employee logs in
    │
    ▼
Backend identifies: tenant_id = "company_a"
    │
    ▼
JWT token includes: tenant_id = "company_a"
    │
    ▼
All API calls filtered:
├─ Query: SELECT * FROM documents 
│         WHERE tenant_id = "company_a"
├─ Result: Only Company A documents
└─ Company B documents: Hidden


Database Isolation:
───────────────────

Option 1: Row-Level Isolation (Recommended)
├─ Single database schema
├─ All tables have tenant_id column
├─ WHERE tenant_id = ? on every query
├─ Pros: Simpler, easier maintenance
└─ Cons: Need careful query discipline

Option 2: Schema-Level Isolation
├─ Separate schema per tenant
├─ company_a.documents, company_b.documents
├─ Database role per tenant
├─ Pros: Stronger isolation
└─ Cons: Operational complexity

Recommended: ROW-LEVEL + Application Checks


Security Enforcement:
─────────────────────

Middleware:
├─ Extract tenant_id from JWT
├─ Store in request context
└─ Make available to all handlers

Repository Pattern:
├─ Override query builder
├─ Automatically add: tenant_id = ? filter
├─ Fail if tenant_id not provided
└─ Never return unfiltered queries

Example:

class DocumentRepository:
    async def get_documents(self, filters):
        # This automatically adds tenant_id filter
        query = Document.select().where(
            Document.tenant_id == request.tenant_id
        )
        # Additional filters applied safely
        return query.apply_filters(filters)


Audit Logging:
──────────────

All cross-tenant access attempts logged:
├─ User ID
├─ Attempted tenant_id
├─ Actual tenant_id
├─ Timestamp
├─ IP Address
└─ Action: DENIED / LOGGED

Alert triggers on:
├─ 5+ failed cross-tenant attempts in 10 min
├─ Admin user accessing different tenant
├─ Unusual access patterns


Testing Multi-Tenancy:
──────────────────────

Test 1: Row-level isolation
├─ Create doc in Company A
├─ Login as Company B user
├─ Attempt to retrieve doc
└─ Verify: 404 NOT FOUND

Test 2: Cross-tenant document
├─ User in Company A views documents
├─ Verify: Only Company A docs shown
├─ Verify: Company B docs absent
└─ Check: Audit log for attempt

Test 3: Admin access
├─ Admin user can query other tenants (with audit)
├─ But limited to admin functions
└─ All changes logged
```

### 6.4 Additional Security Measures

**Input Validation**:
- Pydantic schemas validate all inputs
- File upload validation (type, size, content)
- SQL injection protection (ORM + parameterized queries)
- XSS protection (input sanitization)

**Output Encoding**:
- JSON response encoding
- HTML escaping in templates
- Special character handling

**Prompt Injection Protection**:
- Separate system prompt from user input
- Never concatenate user strings into prompts
- Use templating systems (LangChain)
- Monitor unusual patterns

**Rate Limiting**:
- 100 requests/min per user IP
- 500 requests/hour per token
- Cascading limits for resource-intensive operations
- Reset on token refresh

**Session Management**:
- JWT tokens: 1 hour expiration
- Refresh tokens: 7 days (rotating)
- Logout: Invalidate token immediately
- Revocation: Check revocation list

**Encryption**:
- TLS/HTTPS for all traffic
- Database encryption at rest (AWS managed)
- Sensitive fields (passwords) hashed with bcrypt
- API keys stored in AWS Secrets Manager

**Audit & Monitoring**:
- All sensitive operations logged
- Failed authentication attempts tracked
- Unusual access patterns flagged
- Weekly audit log review

---

## 7. AWS ARCHITECTURE (ap-southeast-2)

### 7.1 Development Environment (Local)

```
Developer Machine (Windows 11)
│
├─ Docker Desktop
│  ├─ PostgreSQL 15 + pgvector
│  ├─ pgAdmin (web UI)
│  └─ Redis 7
│
├─ FastAPI Backend
│  └─ Runs on http://localhost:8000
│
├─ Next.js Frontend
│  └─ Runs on http://localhost:3000
│
└─ Local File Storage
   └─ Documents stored locally for testing

AWS Connection:
├─ AWS Bedrock API (for LLM & embeddings)
├─ AWS IAM (for credentials)
└─ AWS Secrets Manager (for local secrets)
```

### 7.2 Production Architecture (AWS)

```
┌─────────────────────────────────────────────────────────┐
│          AWS PRODUCTION ARCHITECTURE                    │
│          Region: ap-southeast-2 (Sydney)                │
└─────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ CLIENT LAYER                                             │
├──────────────────────────────────────────────────────────┤
│ ├─ Web Browser (Next.js Frontend)                       │
│ ├─ Microsoft Teams App                                  │
│ └─ Mobile Web (Responsive)                              │
└──────────┬───────────────────────────────────────────────┘
           │
        ┌──▼──────────────────────────────────────────────┐
        │ AWS CloudFront (CDN)                            │
        │ ├─ Global edge locations                        │
        │ ├─ Cache static assets                          │
        │ ├─ DDoS protection                              │
        │ └─ SSL/TLS termination                          │
        └──┬───────────────────────────────────────────────┘
           │
        ┌──▼──────────────────────────────────────────────┐
        │ AWS Application Load Balancer (ALB)             │
        │ ├─ Health checks                                │
        │ ├─ SSL termination                              │
        │ ├─ Request routing                              │
        │ └─ Cross-AZ distribution                        │
        └──┬───────────────────────────────────────────────┘
           │
        ┌──▼──────────────────────────────────────────────┐
        │ AWS App Runner (or ECS Fargate)                 │
        │ Container Orchestration                         │
        └─────────────────────────────────────────────────┘
           │
        ┌──▼───────────────────────────────────────────────────┐
        │ COMPUTE SERVICES                                      │
        ├───────────────────────────────────────────────────────┤
        │ ┌─────────────────────────────────────────────────┐   │
        │ │ Container 1: FastAPI Backend                   │   │
        │ │ ├─ app/main.py entrypoint                      │   │
        │ │ ├─ Uvicorn with 4 workers                      │   │
        │ │ ├─ Auto-scaling (2-10 replicas)               │   │
        │ │ └─ Memory: 512MB, CPU: 0.25 vCPU min          │   │
        │ │                                                 │   │
        │ │ Container 2: Nginx Reverse Proxy               │   │
        │ │ ├─ Request routing                             │   │
        │ │ ├─ Compression                                 │   │
        │ │ └─ Static file serving                         │   │
        │ └─────────────────────────────────────────────────┘   │
        │                                                       │
        │ Auto-Scaling Policy:                                 │
        │ ├─ Scale up: CPU > 70% or Memory > 80%             │
        │ ├─ Scale down: CPU < 30% for 5 min                 │
        │ ├─ Max replicas: 10 (cost control)                │
        │ └─ Min replicas: 2 (HA)                            │
        └───────────────────────────────────────────────────────┘
           │
        ┌──┴───────────────────────────────────────────────────┐
        │                                                       │
        ▼                                                       ▼
    ┌────────────────┐                            ┌────────────────┐
    │ DATA LAYER     │                            │ CACHING LAYER  │
    ├────────────────┤                            ├────────────────┤
    │ AWS RDS        │                            │ AWS ElastiCache│
    │ PostgreSQL 15  │                            │ Redis Cluster  │
    │ ├─ Multi-AZ    │                            │ ├─ 2 nodes     │
    │ ├─ Automated   │                            │ ├─ 6GB memory  │
    │ │  backups     │                            │ ├─ Encryption  │
    │ ├─ Read        │                            │ └─ Auto failover
    │ │  replicas    │                            │                │
    │ ├─ 100GB initial│                           │ Use Cases:     │
    │ ├─ Auto-scale  │                            │ ├─ Session     │
    │ ├─ pgvector ext│                            │ ├─ Query cache │
    │ ├─ Encryption  │                            │ ├─ Rate limit  │
    │ ├─ Performance │                            │ └─ Real-time   │
    │ │  Insights    │                            │                │
    │ └─ CloudWatch  │                            └────────────────┘
    │   monitoring   │
    └────────────────┘
           │
        ┌──▼───────────────────────────────────────────────────┐
        │ STORAGE SERVICES                                      │
        ├───────────────────────────────────────────────────────┤
        │ ┌──────────────────────────────────────────────────┐  │
        │ │ AWS S3 (Document Storage)                       │  │
        │ │ Bucket: ai-workforce-academy-{env}-ap-se2       │  │
        │ │ ├─ Versioning enabled                           │  │
        │ │ ├─ Server-side encryption (AES-256)             │  │
        │ │ ├─ Access logging enabled                       │  │
        │ │ ├─ Lifecycle policies:                          │  │
        │ │ │  └─ Archive to Glacier after 90 days          │  │
        │ │ ├─ Bucket policies (restricted access)          │  │
        │ │ └─ CloudFront distribution                      │  │
        │ │                                                  │  │
        │ │ Folders:                                         │  │
        │ │ ├─ /documents/originals                         │  │
        │ │ ├─ /documents/extracted-text                    │  │
        │ │ ├─ /documents/chunks                            │  │
        │ │ └─ /exports/analytics                           │  │
        │ └──────────────────────────────────────────────────┘  │
        └───────────────────────────────────────────────────────┘
           │
        ┌──▼───────────────────────────────────────────────────┐
        │ AI & ML SERVICES                                      │
        ├───────────────────────────────────────────────────────┤
        │ ┌──────────────────────────────────────────────────┐  │
        │ │ AWS Bedrock (LLM + Embeddings)                  │  │
        │ │ ├─ Claude 3 Sonnet (inference)                  │  │
        │ │ │  └─ Price: ~$3 per 1M input tokens            │  │
        │ │ │          ~$15 per 1M output tokens             │  │
        │ │ ├─ Titan Embeddings V2                          │  │
        │ │ │  └─ Price: $0.21 per 1M input tokens          │  │
        │ │ ├─ Request rate: 100 requests/sec               │  │
        │ │ └─ Quota increase via console                   │  │
        │ └──────────────────────────────────────────────────┘  │
        └───────────────────────────────────────────────────────┘
           │
        ┌──▼───────────────────────────────────────────────────┐
        │ IDENTITY & SECURITY                                   │
        ├───────────────────────────────────────────────────────┤
        │ ┌──────────────────────────────────────────────────┐  │
        │ │ AWS IAM                                          │  │
        │ │ ├─ Roles & policies per service                 │  │
        │ │ ├─ Least privilege principle                    │  │
        │ │ ├─ App Runner execution role                    │  │
        │ │ └─ S3 access controlled                         │  │
        │ │                                                  │  │
        │ │ AWS Secrets Manager                             │  │
        │ │ ├─ Store: API keys, DB passwords               │  │
        │ │ ├─ Rotation: Automatic (30 days)               │  │
        │ │ ├─ Encryption: AWS KMS                         │  │
        │ │ └─ Access: IAM controlled                       │  │
        │ │                                                  │  │
        │ │ AWS KMS (Key Management)                        │  │
        │ │ ├─ Encrypt: RDS, S3, Secrets                   │  │
        │ │ ├─ Rotation: Annual                            │  │
        │ │ └─ Audit: CloudTrail logs                      │  │
        │ └──────────────────────────────────────────────────┘  │
        └───────────────────────────────────────────────────────┘
           │
        ┌──▼───────────────────────────────────────────────────┐
        │ MONITORING & LOGGING                                  │
        ├───────────────────────────────────────────────────────┤
        │ ┌──────────────────────────────────────────────────┐  │
        │ │ AWS CloudWatch                                   │  │
        │ │ ├─ Application logs (all services)               │  │
        │ │ ├─ Metrics (CPU, Memory, Latency)              │  │
        │ │ ├─ Alarms (threshold-based)                    │  │
        │ │ ├─ Dashboards (ops view)                       │  │
        │ │ └─ Log retention: 30 days (configurable)       │  │
        │ │                                                  │  │
        │ │ AWS X-Ray (Distributed Tracing)                 │  │
        │ │ ├─ Trace all requests                           │  │
        │ │ ├─ Identify bottlenecks                         │  │
        │ │ └─ Service map visualization                    │  │
        │ │                                                  │  │
        │ │ AWS CloudTrail (Audit)                          │  │
        │ │ ├─ All API calls logged                         │  │
        │ │ ├─ User actions tracked                         │  │
        │ │ ├─ Compliance reporting                         │  │
        │ │ └─ Retention: 90 days (S3 archive)             │  │
        │ └──────────────────────────────────────────────────┘  │
        └───────────────────────────────────────────────────────┘

NETWORK ARCHITECTURE
────────────────────

VPC: ai-workforce-academy-vpc
├─ CIDR: 10.0.0.0/16
│
├─ Public Subnets (ALB)
│  ├─ Subnet 1a: 10.0.1.0/24 (ap-southeast-2a)
│  └─ Subnet 1b: 10.0.2.0/24 (ap-southeast-2b)
│
├─ Private Subnets (App Runner, RDS)
│  ├─ Subnet 2a: 10.0.10.0/24 (ap-southeast-2a)
│  └─ Subnet 2b: 10.0.11.0/24 (ap-southeast-2b)
│
├─ Security Groups
│  ├─ ALB SG: Inbound 80, 443 from 0.0.0.0/0
│  ├─ App SG: Inbound 8000 from ALB SG
│  ├─ RDS SG: Inbound 5432 from App SG
│  └─ ElastiCache SG: Inbound 6379 from App SG
│
├─ NAT Gateway (High Availability)
│  └─ Outbound internet for private subnets
│
└─ VPC Endpoints
   └─ S3 endpoint (no internet for S3)

DOMAIN & DNS
────────────

Domain: aiworkforceacademy.com (or similar)
DNS: AWS Route 53
├─ A record → CloudFront distribution
├─ MX records → Email (if applicable)
└─ CNAME records → Subdomains

SSL/TLS Certificates
├─ Managed by AWS Certificate Manager
├─ Auto-renewal
└─ CloudFront distribution attachment
```

### 7.3 Cost Estimation (USD 200 Budget)

```
Monthly Cost Estimation
────────────────────────

COMPUTE (App Runner)
├─ 2 instances × 512MB × 0.25 vCPU
├─ Running: 24/7 (730 hours)
├─ Price: $0.064/hour per instance
└─ Monthly Cost: $93 (2 × $0.064 × 730)

   Auto-scaling (peak hours):
   ├─ Peak: 5-10 instances
   ├─ Off-peak: 2 instances
   ├─ Average: 4 instances
   └─ Adjusted Monthly: ~$187


DATABASE (RDS PostgreSQL)
├─ Instance: db.t3.micro
├─ 100GB storage
├─ Multi-AZ backup
├─ Price: $0.013/hour + storage
└─ Monthly Cost: ~$30-40


CACHING (ElastiCache Redis)
├─ Small cluster: cache.t3.micro
├─ 2 nodes (HA)
├─ Price: ~$30/month


STORAGE (S3)
├─ Usage: ~50GB documents
├─ Storage: $1.17 per GB/month
├─ Requests: Minimal (cached by CloudFront)
└─ Monthly Cost: ~$60


AI SERVICES (Bedrock)
├─ Claude Sonnet: ~$3 per 1M input tokens, $15 per 1M output tokens
├─ Embeddings: ~$0.21 per 1M input tokens
├─ Usage estimate: 100,000 questions/month
│  └─ Avg 500 tokens input, 1000 tokens output
│  └─ Tokens: 100k × (500 + 1000) = 150M tokens
│  └─ Cost: ~$150-200/month
└─ Monthly Cost: ~$200


NETWORKING
├─ CloudFront data transfer: ~$20/month
├─ NAT Gateway: ~$32/month
└─ Total: ~$52


MONITORING & LOGGING
├─ CloudWatch logs: ~$5/month
├─ X-Ray: ~$2/month
└─ Total: ~$7


TOTAL MONTHLY ESTIMATE
──────────────────────
Compute (App Runner)        $187
Database (RDS)              $35
Cache (ElastiCache)         $30
Storage (S3)                $60
AI Services (Bedrock)       $200
Networking                  $52
Monitoring                  $7
────────────────────────────────
TOTAL                       $571/month

Your Budget: $200/month

ACTION PLAN FOR $200 BUDGET
─────────────────────────────

Month 1-2: TESTING PHASE
├─ All services in DEVELOPMENT mode
├─ Reduced instance sizing (1 × t3.micro)
├─ Smaller database (20GB)
├─ Minimal Bedrock usage
├─ Estimated: $100-120/month
└─ Training on local environment

Month 3: PILOT PHASE
├─ Scale up to production-like config
├─ 100 internal testers
├─ Monitor actual usage
├─ Optimize Bedrock calls
├─ Estimated: $150-200/month

After Month 3: OPTIMIZATION
├─ Based on actual metrics:
│  ├─ Reduce instance count?
│  ├─ Optimize Bedrock models?
│  ├─ Increase document caching?
│  └─ Reduce log retention?
├─ Negotiate AWS support plan
└─ Consider: Spot instances, Reserved Capacity


COST OPTIMIZATION STRATEGIES
──────────────────────────────

1. Use Spot Instances
   ├─ Save 70% on compute
   ├─ Trade-off: 2-min interruption notice
   └─ Good for non-critical services

2. Reserved Capacity
   ├─ Pay upfront for 1-3 year commitment
   ├─ Save 30-40% on on-demand
   └─ After budget, consider for predictable workload

3. Optimize Bedrock
   ├─ Cache common questions
   ├─ Batch embeddings
   ├─ Monitor token usage
   └─ Consider cheaper models for some use cases

4. Database Optimization
   ├─ Use Aurora Serverless v2 (after budget)
   ├─ Pay only for what you use
   └─ Lower baseline cost

5. Network Optimization
   ├─ Use S3 Gateway Endpoint (free)
   ├─ Compress responses (gzip)
   ├─ Cache aggressively
   └─ Reduce CloudFront requests

6. Monitoring
   ├─ Set CloudWatch alarms for high spend
   ├─ Weekly cost reports
   ├─ Identify unused resources
   └─ Terminate idle instances
```

---

## 8. COST ANALYSIS & BUDGET PLANNING

### 8.1 Budget Allocation (USD 200)

```
Recommended Allocation Strategy:
─────────────────────────────────

Month 1: SETUP & TESTING (Phase 2-5)
Budget: $50
├─ Infrastructure: $30
│  └─ Database, storage setup
├─ Testing: $15
│  └─ Bedrock API testing
└─ Contingency: $5

Month 2: FOUNDATION (Phase 6-7)
Budget: $60
├─ Bedrock API: $30
├─ Database scaling: $15
├─ Storage & backups: $10
└─ Monitoring setup: $5

Month 3: FEATURES (Phase 8-10)
Budget: $60
├─ Scaled compute: $30
├─ Bedrock usage: $20
├─ Database performance: $10
└─ CloudWatch & ops: $5

Month 4+: OPTIMIZATION & PRODUCTION
Budget: Depends on actual usage
├─ Monitor spend weekly
├─ Optimize high-cost services
└─ Scale based on user demand
```

### 8.2 Monthly Spend Monitoring

**CloudWatch Budget Alerts:**
- Warning: $150/month
- Critical: $190/month
- Action: Review and optimize services

**Expected Spend Timeline:**
- Phase 2-3 (Backend Foundation): $10-20
- Phase 4 (Auth): $5-10
- Phase 5-6 (Documents + RAG): $20-40
- Phase 7-8 (AI Assistant): $40-80
- Phase 9-13 (Full Platform): $80-200

---

## 9. DEVELOPMENT ROADMAP (PHASES 2-13)

### PHASE 2: BACKEND FOUNDATION (Week 1-2)
**Goal**: Establish FastAPI application with database

**Tasks**:
- [x] Project structure
- [ ] PostgreSQL connection setup
- [ ] SQLAlchemy ORM configuration
- [ ] Database migration setup (Alembic)
- [ ] Configuration management
- [ ] Logging setup
- [ ] Health check endpoints
- [ ] Error handling framework
- [ ] API documentation (Swagger)

**Deliverables**:
- FastAPI application running locally
- PostgreSQL connected
- Swagger UI accessible
- Alembic migrations ready

---

### PHASE 3: FRONTEND FOUNDATION (Week 2-3)
**Goal**: Build Next.js application with basic routing

**Tasks**:
- [ ] Next.js application setup
- [ ] TypeScript configuration
- [ ] Tailwind CSS setup
- [ ] Component library structure
- [ ] Navigation/layout components
- [ ] API client setup
- [ ] Authentication integration
- [ ] Responsive design

**Deliverables**:
- Frontend running on http://localhost:3000
- Basic layout and navigation
- Component hierarchy established

---

### PHASE 4: AUTHENTICATION & ROLES (Week 3-4)
**Goal**: Implement user management and RBAC

**Tasks**:
- [ ] User management endpoints
- [ ] Role creation and assignment
- [ ] JWT token generation
- [ ] Permission system
- [ ] Development auth (until Entra ID available)
- [ ] Login/logout UI
- [ ] Role-based redirects
- [ ] Session management

**Deliverables**:
- Authentication system working
- Role-based access control implemented
- Login page functional

---

### PHASE 5: DOCUMENT MANAGEMENT (Week 4-5)
**Goal**: Document upload, storage, and metadata

**Tasks**:
- [ ] Document upload endpoint
- [ ] File validation
- [ ] S3 integration (or local storage initially)
- [ ] Document metadata schema
- [ ] Document versioning
- [ ] Access control system
- [ ] Document preview (text extraction)
- [ ] Admin approval workflow

**Deliverables**:
- Document upload working
- S3 or local storage functional
- Metadata stored in database

---

### PHASE 6: RAG IMPLEMENTATION (Week 5-7)
**Goal**: Retrieval-Augmented Generation pipeline

**Tasks**:
- [ ] Text extraction (PDF, DOCX, TXT, Markdown)
- [ ] Document chunking strategy
- [ ] Bedrock embeddings integration
- [ ] pgvector setup and indexing
- [ ] Semantic search implementation
- [ ] Permission-aware retrieval
- [ ] Citation system
- [ ] Response grounding checks

**Deliverables**:
- RAG pipeline working end-to-end
- Embeddings stored in pgvector
- Retrieval system tested

---

### PHASE 7: AI TRAINING ASSISTANT (Week 7-9)
**Goal**: LLM-powered chatbot for trainees

**Tasks**:
- [ ] Chat session management
- [ ] Message history storage
- [ ] LLM prompt engineering
- [ ] Bedrock API integration
- [ ] Response formatting
- [ ] Citation display
- [ ] Follow-up suggestions
- [ ] Confidence scoring

**Deliverables**:
- Chat interface working
- AI responses grounded in documents
- Citations displayed

---

### PHASE 8: AGENTIC AI FEATURES (Week 9-11)
**Goal**: Tool-using LLM agents (LangGraph)

**Tasks**:
- [ ] LangGraph setup
- [ ] Agent workflow definition
- [ ] Tool definitions
- [ ] Tool execution framework
- [ ] Assignment generation
- [ ] Quiz generation
- [ ] Answer evaluation
- [ ] Escalation decision logic

**Deliverables**:
- Agents generating assignments
- Quiz generation working
- Escalation system functional

---

### PHASE 9: TRAINING MANAGEMENT (Week 11-13)
**Goal**: Learning paths and progress tracking

**Tasks**:
- [ ] Training module creation
- [ ] Learning path design
- [ ] Progress tracking
- [ ] Assessment system
- [ ] Quiz management
- [ ] Score calculation
- [ ] Progress visualization
- [ ] Trainee dashboard

**Deliverables**:
- Learning paths working
- Progress tracking accurate
- Trainee dashboard functional

---

### PHASE 10: MENTOR & ADMIN PORTALS (Week 13-15)
**Goal**: Complete mentor and admin features

**Tasks**:
- [ ] Mentor dashboard
- [ ] Trainee monitoring
- [ ] Escalation response
- [ ] Admin dashboard
- [ ] User management UI
- [ ] Learning path management UI
- [ ] Document approval workflow
- [ ] Analytics dashboard

**Deliverables**:
- All portals functional
- Full feature parity

---

### PHASE 11: MICROSOFT TEAMS INTEGRATION (Week 15-17)
**Goal**: Teams app connected to backend

**Tasks**:
- [ ] Teams app manifest
- [ ] Teams authentication
- [ ] Ask AI in Teams
- [ ] Notifications in Teams
- [ ] Escalations in Teams
- [ ] Mentor responses in Teams

**Deliverables**:
- Teams app installed
- Core features working

---

### PHASE 12: AWS DEPLOYMENT (Week 17-19)
**Goal**: Production infrastructure on AWS

**Tasks**:
- [ ] AWS infrastructure setup
- [ ] App Runner configuration
- [ ] RDS database setup
- [ ] S3 configuration
- [ ] CloudFront setup
- [ ] IAM policies
- [ ] Secrets Manager setup
- [ ] Monitoring configuration

**Deliverables**:
- Application deployed to AWS
- Database in RDS
- Documents in S3

---

### PHASE 13: SECURITY & PRODUCTION (Week 19-21)
**Goal**: Security hardening and final validation

**Tasks**:
- [ ] Security testing
- [ ] Load testing
- [ ] Multi-tenancy testing
- [ ] Disaster recovery testing
- [ ] Backup validation
- [ ] Documentation finalization
- [ ] Production runbook
- [ ] Go-live planning

**Deliverables**:
- Production-ready system
- All security checks passed
- Ready for rollout

---

## 10. SUCCESS CRITERIA & COMPLETION CHECKLIST

### Project Success Metrics

**Functional**:
- ✓ All 3 portals functional (Trainee, Mentor, Admin)
- ✓ AI assistant answering 95%+ of questions grounded in docs
- ✓ RAG system retrieving relevant documents
- ✓ Authentication and authorization working
- ✓ Multi-tenancy data isolation verified

**Performance**:
- ✓ API response time < 500ms (95th percentile)
- ✓ Chat response time < 3 seconds
- ✓ Search < 1 second
- ✓ Support 100+ concurrent users

**Security**:
- ✓ All data encrypted in transit (HTTPS)
- ✓ Passwords hashed (bcrypt)
- ✓ No secrets in code
- ✓ Audit logs complete
- ✓ Multi-tenancy isolation verified

**Reliability**:
- ✓ 99%+ uptime in testing
- ✓ Database backup working
- ✓ Error handling comprehensive
- ✓ Graceful degradation on failures

**Scalability**:
- ✓ Auto-scaling policies active
- ✓ Database connection pooling
- ✓ Caching layer functional
- ✓ Load tested to 500+ users

---

## NEXT STEPS

**Upon Your Approval of Phase 1 Specification:**

1. ✓ You review this document
2. ✓ Request clarifications or changes
3. ✓ Provide explicit approval
4. → Proceed to **PHASE 2: BACKEND FOUNDATION**

**At Each Phase Completion:**
1. Work is complete and tested
2. You review the work
3. Provide approval or request changes
4. Proceed to next phase

---

**This specification is comprehensive and ready for review.**

**Please review carefully and provide your explicit approval to proceed to Phase 2.**

**Next Phase: Phase 2 - Backend Foundation (Week 1-2)**
