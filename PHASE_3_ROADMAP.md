# Phase 3: API Endpoints & Feature Implementation

**Objective**: Implement all remaining API endpoints and feature domains for the AI Workforce Academy platform.

**Estimated Duration**: 2-3 weeks  
**Start Date**: December 3, 2024

---

## Overview

Phase 3 builds on the Phase 2 foundation to implement the core business logic endpoints. All endpoints will follow the same patterns:
- Repository → Service → Endpoint architecture
- Async/await throughout
- Pydantic validation
- Multi-tenant isolation
- Comprehensive error handling

---

## Domain Breakdown (9 domains, 40+ endpoints)

### 1. Learning Paths & Courses (8 endpoints) - HIGH PRIORITY
**Responsibility**: Manage learning content hierarchy

**Endpoints**:
- `GET /api/v1/learning-paths` - List learning paths
- `POST /api/v1/learning-paths` - Create learning path
- `GET /api/v1/learning-paths/{id}` - Get learning path details
- `PUT /api/v1/learning-paths/{id}` - Update learning path
- `DELETE /api/v1/learning-paths/{id}` - Delete learning path
- `POST /api/v1/learning-paths/{id}/enroll` - Enroll user
- `GET /api/v1/courses` - List courses
- `POST /api/v1/courses` - Create course

**Models Used**:
- LearningPath, Course, Module, Lesson
- UserLearningPath

**Services Needed**:
- LearningPathService
- CourseService

**Files to Create**:
- `backend/app/repositories/learning.py`
- `backend/app/services/learning.py`
- `backend/app/schemas/learning.py`
- `backend/app/api/v1/endpoints/learning.py`

---

### 2. Assessments (6 endpoints) - HIGH PRIORITY
**Responsibility**: Quiz and test management

**Endpoints**:
- `GET /api/v1/assessments` - List assessments
- `POST /api/v1/assessments` - Create assessment
- `GET /api/v1/assessments/{id}` - Get assessment details
- `POST /api/v1/assessments/{id}/start` - Start assessment attempt
- `POST /api/v1/assessments/{id}/submit` - Submit assessment
- `GET /api/v1/assessments/{id}/results` - Get user's results

**Models Used**:
- Assessment, AssessmentQuestion, UserAssessment

**Services Needed**:
- AssessmentService

**Files to Create**:
- `backend/app/repositories/assessment.py`
- `backend/app/services/assessment.py`
- `backend/app/schemas/assessment.py`
- `backend/app/api/v1/endpoints/assessments.py`

---

### 3. Assignments (7 endpoints) - HIGH PRIORITY
**Responsibility**: Assignment lifecycle management

**Endpoints**:
- `GET /api/v1/assignments` - List assignments
- `POST /api/v1/assignments` - Create assignment
- `GET /api/v1/assignments/{id}` - Get assignment details
- `POST /api/v1/assignments/{id}/submit` - Submit assignment
- `GET /api/v1/assignments/{id}/submissions` - Get submissions
- `POST /api/v1/assignments/{id}/grade` - Grade submission
- `PUT /api/v1/assignments/{id}` - Update assignment

**Models Used**:
- Assignment, UserAssignment, AssignmentSubmission

**Services Needed**:
- AssignmentService

**Files to Create**:
- `backend/app/repositories/assignment.py`
- `backend/app/services/assignment.py`
- `backend/app/schemas/assignment.py`
- `backend/app/api/v1/endpoints/assignments.py`

---

### 4. Documents & RAG (8 endpoints) - MEDIUM PRIORITY
**Responsibility**: Document management and RAG pipeline

**Endpoints**:
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document
- `GET /api/v1/documents/{id}/chunks` - Get document chunks
- `POST /api/v1/documents/search` - Vector similarity search
- `GET /api/v1/documents/{id}/status` - Check processing status
- `POST /api/v1/documents/{id}/reprocess` - Reprocess document

**Models Used**:
- Document, DocumentChunk, DocumentEmbedding

**Services Needed**:
- DocumentService
- RAGService (chunking, embedding, search)

**Files to Create**:
- `backend/app/repositories/document.py`
- `backend/app/services/document.py`
- `backend/app/services/rag.py` (embedding & search)
- `backend/app/schemas/document.py`
- `backend/app/api/v1/endpoints/documents.py`

**External Integration**:
- AWS S3 for file storage
- AWS Bedrock for embeddings

---

### 5. Chat & AI Coaching (6 endpoints) - MEDIUM PRIORITY
**Responsibility**: AI-powered conversational learning

**Endpoints**:
- `POST /api/v1/chat/sessions` - Create chat session
- `GET /api/v1/chat/sessions` - List sessions
- `GET /api/v1/chat/sessions/{id}` - Get session details
- `POST /api/v1/chat/sessions/{id}/messages` - Send message
- `GET /api/v1/chat/sessions/{id}/messages` - Get messages
- `DELETE /api/v1/chat/sessions/{id}` - Delete session

**Models Used**:
- ChatSession, ChatMessage

**Services Needed**:
- ChatService
- LLMService (Bedrock integration)
- RAGService (context retrieval)

**Files to Create**:
- `backend/app/repositories/chat.py`
- `backend/app/services/chat.py`
- `backend/app/services/llm.py` (Bedrock wrapper)
- `backend/app/schemas/chat.py`
- `backend/app/api/v1/endpoints/chat.py`

**External Integration**:
- AWS Bedrock for Claude AI
- Document embeddings for RAG context

---

### 6. Analytics & Reporting (5 endpoints) - MEDIUM PRIORITY
**Responsibility**: Learning analytics and dashboards

**Endpoints**:
- `GET /api/v1/analytics/users/{id}/progress` - User learning progress
- `GET /api/v1/analytics/tenants/{id}/summary` - Tenant-wide analytics
- `GET /api/v1/analytics/courses/{id}/engagement` - Course engagement metrics
- `GET /api/v1/analytics/assessments/{id}/scores` - Assessment score distribution
- `GET /api/v1/analytics/export` - Export analytics data

**Models Used**:
- All models for aggregation

**Services Needed**:
- AnalyticsService

**Files to Create**:
- `backend/app/services/analytics.py`
- `backend/app/schemas/analytics.py`
- `backend/app/api/v1/endpoints/analytics.py`

---

### 7. Admin Functions (6 endpoints) - LOWER PRIORITY
**Responsibility**: Administrative operations

**Endpoints**:
- `GET /api/v1/admin/users` - List all users (admin view)
- `POST /api/v1/admin/users/{id}/roles` - Assign roles
- `GET /api/v1/admin/tenants` - List tenants
- `POST /api/v1/admin/tenants` - Create tenant
- `GET /api/v1/admin/audit-logs` - View audit logs
- `POST /api/v1/admin/settings` - Update system settings

**Models Used**:
- User, Role, Permission, AuditLog, Tenant

**Services Needed**:
- AdminService

**Files to Create**:
- `backend/app/services/admin.py`
- `backend/app/schemas/admin.py`
- `backend/app/api/v1/endpoints/admin.py`

---

### 8. Roles & Permissions (4 endpoints) - LOWER PRIORITY
**Responsibility**: RBAC system

**Endpoints**:
- `GET /api/v1/roles` - List roles
- `POST /api/v1/roles` - Create role
- `GET /api/v1/permissions` - List permissions
- `POST /api/v1/users/{id}/roles` - Assign role to user

**Models Used**:
- Role, Permission, UserRole, RolePermission

**Services Needed**:
- RoleService

**Files to Create**:
- `backend/app/repositories/role.py`
- `backend/app/services/role.py`
- `backend/app/schemas/role.py`
- `backend/app/api/v1/endpoints/roles.py`

---

### 9. Integrations (3 endpoints) - LOWER PRIORITY
**Responsibility**: External system integrations

**Endpoints**:
- `POST /api/v1/integrations/entra-id/sync` - Sync Entra ID users
- `POST /api/v1/integrations/lms/export` - Export to LMS format
- `POST /api/v1/integrations/webhooks/{id}` - Webhook handler

**Models Used**:
- N/A (integration endpoints)

**Services Needed**:
- EntraIDService
- LMSExportService
- WebhookService

**Files to Create**:
- `backend/app/services/integrations/` (directory)
- `backend/app/schemas/integrations.py`
- `backend/app/api/v1/endpoints/integrations.py`

---

## Implementation Priority

### Sprint 1 (Week 1) - HIGH PRIORITY
1. **Learning Paths & Courses** (8 endpoints)
   - Repository, Service, Schemas, Endpoints
   - Tests for all CRUD operations

2. **Assessments** (6 endpoints)
   - Quiz/test lifecycle
   - Scoring logic
   - Attempt tracking

3. **Assignments** (7 endpoints)
   - Assignment lifecycle
   - Submission handling
   - Grading workflow

### Sprint 2 (Week 2) - MEDIUM PRIORITY
4. **Documents & RAG** (8 endpoints)
   - File upload to S3
   - Document chunking
   - Vector embeddings
   - Similarity search

5. **Chat & AI Coaching** (6 endpoints)
   - Chat sessions
   - Message persistence
   - Bedrock integration
   - RAG context retrieval

### Sprint 3 (Week 3) - LOWER PRIORITY
6. **Analytics** (5 endpoints)
   - Progress calculation
   - Engagement metrics
   - Score distribution

7. **Admin** (6 endpoints)
   - User management
   - Tenant management
   - Audit log viewing

8. **Roles & Permissions** (4 endpoints)
   - Role creation
   - Permission assignment
   - RBAC middleware

9. **Integrations** (3 endpoints)
   - Entra ID sync
   - LMS export
   - Webhooks

---

## Shared Components

### Middleware & Utilities
- **Authentication Middleware** - Validate JWT and extract user
- **Multi-Tenant Middleware** - Enforce tenant isolation
- **Error Handling** - Standardized error responses
- **Pagination** - Reusable pagination for list endpoints
- **Audit Logging** - Log all mutations to AuditLog table

### Services Framework
- **BaseService** - Common service patterns
- **CacheService** - Redis caching (optional)
- **StorageService** - S3 wrapper
- **EmailService** - Notifications (optional)

### Testing
- **Service test templates** for all domains
- **Integration tests** for endpoint workflows
- **Mock AWS services** for testing
- **Performance tests** for search/analytics

---

## Technical Requirements

### New Dependencies
```
# RAG & Embeddings
pgvector==0.2.0
pinecone-client==3.0.0  # Optional

# AWS Integration
boto3==1.28.0
botocore==1.31.0

# LLM Integration
anthropic==0.7.0  # For structured calls
langchain==0.0.350  # Optional

# Utilities
python-multipart==0.0.6  # File uploads
aiofiles==23.2.1  # Async file ops
```

### Configuration Updates
- S3 bucket configuration
- Bedrock model endpoints
- Chunk size parameters
- Vector dimension (1536 for Titan)
- Similarity threshold (0.7)

---

## Validation Checklist

- [ ] All 40+ endpoints implemented
- [ ] Repository pattern for all domains
- [ ] Service layer with business logic
- [ ] Pydantic schemas for all endpoints
- [ ] 50+ new tests (5+ per domain)
- [ ] Multi-tenant isolation verified
- [ ] Error handling comprehensive
- [ ] API documentation updated
- [ ] Performance optimized
- [ ] Security hardened

---

## Deployment Readiness

### Code Quality
- [ ] Type hints 100%
- [ ] Test coverage >80%
- [ ] Linting passed
- [ ] Security review passed

### Infrastructure
- [ ] PostgreSQL with pgvector
- [ ] S3 bucket configured
- [ ] Bedrock access configured
- [ ] Rate limiting enabled

### Documentation
- [ ] API endpoints documented
- [ ] Database schema documented
- [ ] Configuration guide
- [ ] Deployment guide

---

## Success Criteria

✅ All 9 domains functional
✅ 40+ endpoints working
✅ 50+ tests passing
✅ Multi-tenancy validated
✅ RAG pipeline functional
✅ Chat integration working
✅ Performance acceptable
✅ Security requirements met

---

**Phase 3 Target**: Complete all endpoints and business logic  
**Phase 4**: Frontend integration, performance tuning, production hardening

---

*Last Updated*: December 3, 2024  
*Status*: Planning  
*Ready to Start*: YES
