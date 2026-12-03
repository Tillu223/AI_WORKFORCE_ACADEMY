# Phase 10D: Final API Design — Missing Backend Endpoints

**Date**: 2026-12-03
**Phase**: 10D — Missing Backend API Implementation
**Status**: FINAL DESIGN v3.3 — Pending approval before implementation
**Revision**: 3.3 — 3 fifth-round corrections applied (see changelog at end)

---

## Overview

Six frontend pages are fully built but stub-blocked because their backend APIs do not exist. This document defines the final API contracts, new database models, authorization rules, lifecycles, and integration plan required to make them functional.

### Pages to Unblock

| # | Route | Frontend Service Method | Backend Status |
|---|-------|------------------------|----------------|
| 1 | `/mentor/trainees` | `mentorService.getTrainees()` | **Missing** |
| 2 | `/mentor/progress` | `mentorService.getTrainees()` (shared) | **Missing** |
| 3 | `/mentor/feedback` | `mentorService.getFeedback()` | **Missing** |
| 4 | `/mentor/support` | `mentorService.getSupportRequests()` | **Missing** |
| 5 | `/admin/organizations` | `adminService.getTenants()` + `getTenantStats()` | **Missing** |
| 6 | `/admin/mentors` | `adminService.getMentors()` | **Missing** |

---

## Design Question Resolutions

### DQ-1: Support Request Lifecycle

**Finding**: No existing support request creation endpoint exists in the codebase.

**Decision**: A new `POST /api/v1/support-requests` endpoint is required for trainees to create tickets. Without it, the SupportRequest model would be disconnected — data only via seed scripts with no production creation path.

**Lifecycle**:

```
Trainee creates ticket (POST /support-requests)
         |
         v
      [open]  ---- Mentor: open→in_progress ---->  [in_progress]
         ^                                               |
         |            Mentor: in_progress→resolved       |
         |<----------------------------------------------+
         |                                               |
         |   Trainee (own ticket): resolved→open         v
         +-------------------------------------- [resolved]
                                                    |
                                   Mentor: resolved→closed
                                                    |
                                                    v
                                                [closed] (terminal)
```

| Rule | Detail |
|------|--------|
| **Ticket ownership** | `trainee_id` from JWT (creator). Never from request body. |
| **Tenant ownership** | `tenant_id` from JWT. All queries filter by tenant. |
| **Mentor assignment** | Auto-assigned: system looks up MentorTrainee for the trainee. If exactly one active mentor, `mentor_id` is set. If multiple or none, `mentor_id` is NULL (any mentor in the trainee's set can see it). |
| **Status transitions** | Validated as backend business rules — see Section 4 for the explicit transition table, role constraints, and `resolved_at` clearing behavior. |
| **Who can view** | Trainee: own tickets. Mentor: tickets from assigned trainees. |
| **Who updates status** | Mentor (assigned or any mentor of that trainee) via `PUT /mentors/me/support-requests/{id}/status`. Trainee can only reopen own resolved ticket via `PUT /support-requests/{id}/status` (new in v3.1). Only mentors can move `resolved → closed`. `closed` is terminal — no transitions out. |
| **Trainee self-view** | YES — `GET /api/v1/support-requests/me` returns trainee's own tickets. |

**Endpoints added to scope**:
- `POST /api/v1/support-requests` — Trainee creates a support request
- `GET /api/v1/support-requests/me` — Trainee views own support requests
- `PUT /api/v1/support-requests/{request_id}/status` — Trainee reopens own resolved ticket (v3.1)

### DQ-2: Mentor-Trainee Assignment Lifecycle

**Finding**: No existing mechanism populates mentor-trainee relationships. Enrollments (`CourseEnrollment`, `LearningPathEnrollment`) are entirely self-service — a trainee enrolls themselves via JWT identity. No enrollment flow involves a mentor.

**Decision**:

| Aspect | Decision |
|--------|----------|
| **New table** | `mentor_trainee` — the only source of truth for "who mentors whom" |
| **Initial population** | Seed script (`seed_e2e_test_users.py`) creates MentorTrainee row: qa.mentor -> qa.trainee |
| **No duplication** | This is the ONLY mechanism. No parallel assignment system exists or will be created. |
| **Future admin workflow** | Out of scope for Phase 10D. Documented here for future phases: an admin endpoint `POST /api/v1/admin/mentor-assignments` could create/deactivate MentorTrainee rows. This is not built now. |
| **Deactivation** | `is_active = false` on the MentorTrainee row. The row is preserved (audit trail). Deactivated relationships are excluded from all mentor queries. |

#### Idempotent Seed Script Behavior (v3.0)

The seed script extension for MentorTrainee must follow a find-reactivate-create pattern to be safe for repeated runs:

```
1. Query: SELECT * FROM mentor_trainee
     WHERE tenant_id = :tenant AND mentor_id = :mentor AND trainee_id = :trainee

2. If row exists AND is_active = true:
     -> No-op. Log "Relationship already active."

3. If row exists AND is_active = false:
     -> Set is_active = true, updated_at = now()
     -> Log "Reactivated existing relationship."

4. If no row exists:
     -> Validate: mentor.tenant_id == tenant.id
     -> Validate: trainee.tenant_id == tenant.id
     -> Validate: mentor has role 'mentor'
     -> Validate: trainee has role 'trainee'
     -> INSERT new MentorTrainee row
     -> Log "Created new relationship."
```

**Guarantees**:
- No duplicate rows on re-run (enforced by unique constraint + lookup-first logic)
- Inactive relationships are reactivated, not duplicated
- Mentor, trainee, and tenant must all belong together (same tenant)
- Role validation prevents assigning a non-mentor as a mentor

#### Idempotent Seed Script Behavior — MentorFeedback (v3.2, updated v3.3)

Seed records for `MentorFeedback` must follow a find-or-create pattern using a deterministic lookup key:

```
Lookup key: (tenant_id, mentor_id, trainee_id, feedback_type, seed_identifier)
  where seed_identifier is an exact match on a stable prefix embedded in content
  (e.g., "[SEED-FB-001]" at the start of the content field)

1. Query: SELECT * FROM mentor_feedback
     WHERE tenant_id = :tenant AND mentor_id = :mentor AND trainee_id = :trainee
       AND feedback_type = :type AND content LIKE :seed_prefix || '%'

2. If row exists:
     -> No-op. Log "Feedback record already exists."

3. If no row exists:
     -> Validate: mentor has active MentorTrainee relationship with trainee
     -> INSERT new MentorFeedback row with content starting with seed_identifier
     -> Log "Created seed feedback record."
```

**Guarantees**:
- No duplicate seed feedback on re-run (lookup-first logic with stable identifier)
- Existing records are never deleted or modified
- Seed content is deterministic (same identifier on every run)

**v3.3 Concurrency Limitation**: This lookup-first pattern is safe for **sequential re-runs** only. It does NOT guarantee uniqueness under concurrent executions (two parallel seed runs could both pass the SELECT check before either INSERTs). Database-level unique constraints would be required for concurrency-safe seeding, which is outside Phase 10D scope since seed scripts are single-threaded administrative operations.

#### Idempotent Seed Script Behavior — SupportRequest (v3.2)

Seed records for `SupportRequest` must follow a find-or-create pattern using a deterministic lookup key:

```
Lookup key: (tenant_id, trainee_id, subject)
  Subject is unique per trainee for seed data (e.g., "QA Seed Support Request 1")

1. Query: SELECT * FROM support_request
     WHERE tenant_id = :tenant AND trainee_id = :trainee AND subject = :subject

2. If row exists:
     -> No-op. Log "Support request already exists."

3. If no row exists:
     -> Validate: trainee.tenant_id == tenant.id
     -> INSERT new SupportRequest row with status = "open"
     -> Log "Created seed support request."
```

**Guarantees**:
- No duplicate seed support requests on re-run (lookup-first logic)
- Existing records are never deleted or modified
- Status is always "open" for newly created seed records
- Seed subjects are deterministic and identifiable (prefixed with "QA Seed")

**v3.3 Concurrency Limitation**: Same as MentorFeedback — safe for sequential re-runs only. Not concurrency-safe without database unique constraints on the lookup key.

### DQ-3: Organization Authorization — Role and Permission Matrix

**Finding**: The codebase has NO concept of "platform administrator" vs "tenant administrator." The `Role` model is tenant-scoped (`Role.tenant_id` is a required FK). Role names are simple strings: `trainee`, `mentor`, `instructor`, `admin`. The `users.py` endpoint also accepts `hr` as an admin equivalent. There is no cross-tenant superuser role.

**Decision**: The term "admin" means **tenant administrator** — an admin within a single tenant. Access to organization-level data is scoped by the admin's own `tenant.organization_id`.

#### Role-Permission Matrix (v3.0)

| Resource | trainee | mentor | instructor | admin |
|----------|---------|--------|------------|-------|
| Own profile | R | R | R | R |
| Own enrollments | RW | -- | -- | -- |
| Own support requests | RW | -- | -- | -- |
| Assigned trainees | -- | R | -- | -- |
| Mentor's own feedback | -- | RW | -- | -- |
| Assigned trainee support tickets | -- | RW | -- | -- |
| Organization tenant list | -- | -- | -- | R |
| Organization tenant stats | -- | -- | -- | R |
| Mentor listing (tenant) | -- | -- | -- | R |
| User management (tenant) | -- | -- | -- | RW |

**R** = Read, **W** = Write (create/update), **RW** = Both, **--** = No access

**v3.0 change**: Removed admin R access for feedback and support request resources. No admin endpoints for those resources are in Phase 10D scope. Admin feedback/support viewing may be added in a future phase — see Section 13 (Exclusions).

**v3.1 change — Tenant-scoped role checks**: The existing `require_admin` in `users.py` checks `role.name in ("admin", "hr")` but does NOT verify `role.tenant_id == current_user.tenant_id`. Because the `user_role` M2M table has no `tenant_id` column, a user could theoretically hold a role from a different tenant. All new role-check dependency factories (`require_mentor`, `require_admin`, `require_trainee`) MUST add tenant scoping: `any(role.name == X and role.tenant_id == current_user.tenant_id for role in current_user.roles)`. This prevents a user with a cross-tenant role from gaining unauthorized access. See Section 3 for updated auth code.

#### Tenant Boundary Enforcement

| Endpoint | Boundary Rule |
|----------|--------------|
| `GET /organizations/tenants` | Returns tenants where `tenant.organization_id == current_user.tenant.organization_id`. See NULL org_id rule below. |
| `GET /organizations/tenants/{id}/stats` | Requested tenant must share `organization_id` with current user's tenant. See NULL org_id rule below. |
| `GET /admin/mentors` | Returns mentors where `user.tenant_id == current_user.tenant_id` |
| All mentor `/me/` endpoints | Queries filter by `current_user.tenant_id` AND `mentor_id == current_user.id` |
| Trainee support requests | Queries filter by `current_user.tenant_id` AND `trainee_id == current_user.id` |

**v3.1 — NULL `organization_id` defensive behavior**: Although `Tenant.organization_id` is `Mapped[int]` (NOT nullable in the current model), the service layer must handle the case defensively. If `current_user.tenant.organization_id` is NULL or cannot be resolved: return **only the admin's own tenant** (never return all tenants where `organization_id IS NULL`). For stats: allow stats only for the admin's own `tenant_id`. This prevents data leakage if a future migration or data issue introduces a NULL organization_id. The rule: **NULL org_id → single-tenant scope, never multi-tenant query with `WHERE organization_id IS NULL`**.

### DQ-4: Feedback Authorization

| Operation | Who | Constraint |
|-----------|-----|-----------|
| **Create feedback** | Mentor | `mentor_id` from JWT. `trainee_id` must be in mentor's active MentorTrainee set. `tenant_id` from JWT. |
| **View own feedback** | Mentor | Returns feedback where `mentor_id == current_user.id` AND `tenant_id == current_user.tenant_id`. |
| **Edit feedback** | Mentor | Only if `mentor_id == current_user.id`. Can update `content`, `feedback_type`, `is_private`. Cannot change `trainee_id`. |
| **Delete feedback** | Nobody | No hard delete. No soft delete for MVP. Mentor can edit content to redact. |

**Trainee feedback viewing**: DEFERRED. No trainee feedback viewing page exists in the frontend (`/trainee/feedback` is not a route). The endpoint `GET /api/v1/feedback/me` is excluded from Phase 10D. When implemented in a future phase, it must filter `is_private = False` to never expose private feedback to trainees.

**Nullable mentor_name (v3.0)**: When constructing `MentorFeedbackResponse`, the service layer must handle `mentor_id = NULL` (deleted mentor via ON DELETE SET NULL). The `mentor_name` response field is `Optional[str]` — returns `None` when the mentor record no longer exists.

**Audit fields**: Every `MentorFeedback` record has `created_at` (auto, immutable) and `updated_at` (set on edit). Additionally, create and update operations write to the `audit_log` table with `action = "feedback.create"` / `"feedback.update"`, `resource_type = "mentor_feedback"`, `resource_id = str(feedback.id)`. Audit writes happen within the same database transaction as the data mutation.

**Endpoint added to scope**:
- `PUT /api/v1/mentors/me/feedback/{feedback_id}` — Mentor updates own feedback

### DQ-5: Database Integrity

#### MentorTrainee

```python
class MentorTrainee(Base):
    __tablename__ = "mentor_trainee"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False)
    mentor_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("tenant_id", "mentor_id", "trainee_id", name="uq_mentor_trainee"),
        Index("ix_mentor_trainee_mentor_tenant", "mentor_id", "tenant_id"),
        Index("ix_mentor_trainee_trainee_tenant", "trainee_id", "tenant_id"),
    )
```

| Field | Type | Constraint |
|-------|------|-----------|
| `id` | Integer | PK, auto-increment |
| `tenant_id` | Integer | FK -> `tenant.id`, ON DELETE CASCADE, NOT NULL |
| `mentor_id` | Integer | FK -> `user.id`, ON DELETE CASCADE, NOT NULL |
| `trainee_id` | Integer | FK -> `user.id`, ON DELETE CASCADE, NOT NULL |
| `assigned_at` | DateTime | NOT NULL, default `datetime.utcnow` |
| `is_active` | Boolean | NOT NULL, default `true` |
| `created_at` | DateTime | NOT NULL, default `datetime.utcnow` |
| `updated_at` | DateTime | NOT NULL, default `datetime.utcnow`, onupdate `datetime.utcnow` |

**Unique**: `(tenant_id, mentor_id, trainee_id)` — prevents duplicate assignments within a tenant. Implicit index covers `tenant_id`-leading queries.
**Composite indexes**: `(mentor_id, tenant_id)` for mentor lookup, `(trainee_id, tenant_id)` for trainee lookup. No standalone single-column indexes — composites cover single-column queries via leftmost prefix.
**Soft deletion**: `is_active = false`. Row preserved for audit trail.

**v3.0 changes**: Timestamps corrected to `DateTime` without timezone + `default=datetime.utcnow` (matching Organization, User, LearningPath, Assignment models). `updated_at` changed to NOT NULL with default (matching codebase pattern). Redundant single-column indexes on `tenant_id`, `mentor_id`, `trainee_id` removed — covered by unique constraint and composite indexes.

#### MentorFeedback

```python
class MentorFeedback(Base):
    __tablename__ = "mentor_feedback"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False)
    mentor_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    feedback_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("ix_mentor_feedback_tenant_id", "tenant_id"),
        Index("ix_mentor_feedback_mentor_tenant", "mentor_id", "tenant_id"),
        Index("ix_mentor_feedback_trainee_tenant", "trainee_id", "tenant_id"),
        CheckConstraint("feedback_type IN ('progress', 'recommendation', 'general')", name="ck_feedback_type"),
    )
```

| Field | Type | Constraint |
|-------|------|-----------|
| `id` | Integer | PK, auto-increment |
| `tenant_id` | Integer | FK -> `tenant.id`, ON DELETE CASCADE, NOT NULL |
| `mentor_id` | Integer | FK -> `user.id`, ON DELETE SET NULL, nullable (preserves feedback if mentor deleted) |
| `trainee_id` | Integer | FK -> `user.id`, ON DELETE CASCADE, NOT NULL |
| `feedback_type` | String(50) | NOT NULL, CHECK IN ('progress', 'recommendation', 'general') |
| `content` | Text | NOT NULL |
| `is_private` | Boolean | NOT NULL, default `false` |
| `created_at` | DateTime | NOT NULL, default `datetime.utcnow` |
| `updated_at` | DateTime | NOT NULL, default `datetime.utcnow`, onupdate `datetime.utcnow` |

**No soft delete**: Feedback is permanent. Mentor can edit content to redact.
**ON DELETE SET NULL for mentor_id**: If a mentor is deleted, their feedback remains readable with `mentor_id = NULL` and `mentor_name = None` in responses.

**Indexes**: `tenant_id` standalone (admin-scope future queries), composite `(mentor_id, tenant_id)` and `(trainee_id, tenant_id)`. No standalone `mentor_id` or `trainee_id` (covered by composites via leftmost prefix).

**v3.0 changes**: Timestamps corrected. `updated_at` changed to NOT NULL with default. Redundant standalone `mentor_id` and `trainee_id` indexes removed. Standalone `tenant_id` index retained for tenant-scope queries.

#### SupportRequest

```python
class SupportRequest(Base):
    __tablename__ = "support_request"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    mentor_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="normal")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        Index("ix_support_request_tenant_id", "tenant_id"),
        Index("ix_support_request_status", "status"),
        Index("ix_support_request_trainee_tenant", "trainee_id", "tenant_id"),
        Index("ix_support_request_mentor_status", "mentor_id", "status"),
        CheckConstraint("priority IN ('low', 'normal', 'high', 'urgent')", name="ck_support_priority"),
        CheckConstraint("status IN ('open', 'in_progress', 'resolved', 'closed')", name="ck_support_status"),
    )
```

| Field | Type | Constraint |
|-------|------|-----------|
| `id` | Integer | PK, auto-increment |
| `tenant_id` | Integer | FK -> `tenant.id`, ON DELETE CASCADE, NOT NULL |
| `trainee_id` | Integer | FK -> `user.id`, ON DELETE CASCADE, NOT NULL |
| `mentor_id` | Integer | FK -> `user.id`, ON DELETE SET NULL, nullable (auto-assigned from MentorTrainee) |
| `subject` | String(255) | NOT NULL |
| `description` | Text | NOT NULL |
| `priority` | String(20) | NOT NULL, default `"normal"`, CHECK IN ('low', 'normal', 'high', 'urgent') |
| `status` | String(20) | NOT NULL, default `"open"`, CHECK IN ('open', 'in_progress', 'resolved', 'closed') |
| `created_at` | DateTime | NOT NULL, default `datetime.utcnow` |
| `updated_at` | DateTime | NOT NULL, default `datetime.utcnow`, onupdate `datetime.utcnow` |
| `resolved_at` | DateTime | Nullable, set when status -> `"resolved"`, cleared on reopen |

**No soft delete**: Support requests are permanent records. Status `"closed"` serves as archival.

**Indexes**: `tenant_id` standalone, `status` standalone, composite `(trainee_id, tenant_id)` and `(mentor_id, status)`. No standalone `trainee_id` or `mentor_id` (covered by composites).

**v3.0 changes**: Timestamps corrected. `updated_at` changed to NOT NULL with default. `resolved_at` behavior on reopen documented (cleared to NULL). Redundant standalone indexes removed.

#### Migration Plan

**Migration file**: `backend/alembic/versions/005_mentor_support_tables.py`

**Revision**: `005`
**Down revision**: `004` (follows `004_notification_tables.py` in the actual Alembic chain)

#### Upgrade

```sql
-- Table 1: mentor_trainee
CREATE TABLE mentor_trainee (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    mentor_id INTEGER NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    trainee_id INTEGER NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_mentor_trainee UNIQUE (tenant_id, mentor_id, trainee_id)
);
CREATE INDEX ix_mentor_trainee_mentor_tenant ON mentor_trainee(mentor_id, tenant_id);
CREATE INDEX ix_mentor_trainee_trainee_tenant ON mentor_trainee(trainee_id, tenant_id);

-- Table 2: mentor_feedback
CREATE TABLE mentor_feedback (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    mentor_id INTEGER REFERENCES "user"(id) ON DELETE SET NULL,
    trainee_id INTEGER NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    feedback_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    is_private BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_feedback_type CHECK (feedback_type IN ('progress', 'recommendation', 'general'))
);
CREATE INDEX ix_mentor_feedback_tenant_id ON mentor_feedback(tenant_id);
CREATE INDEX ix_mentor_feedback_mentor_tenant ON mentor_feedback(mentor_id, tenant_id);
CREATE INDEX ix_mentor_feedback_trainee_tenant ON mentor_feedback(trainee_id, tenant_id);

-- Table 3: support_request
CREATE TABLE support_request (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    trainee_id INTEGER NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    mentor_id INTEGER REFERENCES "user"(id) ON DELETE SET NULL,
    subject VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'normal',
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMP,
    CONSTRAINT ck_support_priority CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    CONSTRAINT ck_support_status CHECK (status IN ('open', 'in_progress', 'resolved', 'closed'))
);
CREATE INDEX ix_support_request_tenant_id ON support_request(tenant_id);
CREATE INDEX ix_support_request_status ON support_request(status);
CREATE INDEX ix_support_request_trainee_tenant ON support_request(trainee_id, tenant_id);
CREATE INDEX ix_support_request_mentor_status ON support_request(mentor_id, status);
```

#### Downgrade

```sql
DROP TABLE IF EXISTS support_request;
DROP TABLE IF EXISTS mentor_feedback;
DROP TABLE IF EXISTS mentor_trainee;
```

**Safety**: All three tables are new. Downgrade drops only new tables — no existing data is affected. Drop order has no dependency constraints between the three tables.

**v3.0 changes**: Column types changed from `TIMESTAMPTZ` to `TIMESTAMP` (matching existing tables). `updated_at` changed from nullable to `NOT NULL DEFAULT NOW()`. Redundant single-column indexes removed (8 indexes removed across 3 tables). Total indexes: 2 (mentor_trainee) + 3 (mentor_feedback) + 4 (support_request) = 9 indexes + 1 unique constraint.

### DQ-6: Final Design Documentation

All corrections incorporated below. The remainder of this document constitutes the final design.

**v3.0**: Admin mentors endpoint (`GET /api/v1/admin/mentors`) is served by a dedicated router file: `backend/app/api/v1/endpoints/admin_mentors.py` with router prefix `/admin`. See Section 9 (File Plan) for the updated file list.

---

## 1. Final Database Model Design

Three new tables. No modifications to existing tables.

| Table | Purpose | Rows (seed) |
|-------|---------|-------------|
| `mentor_trainee` | Maps mentor <-> trainee relationships | 1 (qa.mentor -> qa.trainee) |
| `mentor_feedback` | Stores mentor feedback to trainees | 2 (seed examples) |
| `support_request` | Trainee-initiated support tickets | 2 (seed examples) |

Full column definitions: see DQ-5 above. All new models use the codebase-standard timestamp pattern: `DateTime` (no timezone), `default=datetime.utcnow`, `onupdate=datetime.utcnow`.

---

## 2. Final Endpoint List

### Mentor Endpoints — Router: `/api/v1/mentors`
**File**: `backend/app/api/v1/endpoints/mentors.py`

| # | Method | Path | Auth | Purpose |
|---|--------|------|------|---------|
| 1 | GET | `/mentors/me/trainees` | mentor | List assigned trainees with progress summaries |
| 2 | GET | `/mentors/me/feedback` | mentor | List feedback created by this mentor |
| 3 | POST | `/mentors/me/feedback` | mentor | Create feedback for an assigned trainee |
| 4 | PUT | `/mentors/me/feedback/{feedback_id}` | mentor | Update own feedback |
| 5 | GET | `/mentors/me/support-requests` | mentor | List support requests from assigned trainees |
| 6 | PUT | `/mentors/me/support-requests/{request_id}/status` | mentor | Update support request status |

### Trainee Support Endpoints — Router: `/api/v1/support-requests`
**File**: `backend/app/api/v1/endpoints/support_requests.py`

| # | Method | Path | Auth | Purpose |
|---|--------|------|------|---------|
| 7 | POST | `/support-requests` | trainee | Create a support request |
| 8 | GET | `/support-requests/me` | trainee | List own support requests |
| 9 | PUT | `/support-requests/{request_id}/status` | trainee | Reopen own resolved ticket (v3.1) |

### Admin Endpoints

| # | Method | Path | File | Router Prefix | Auth | Purpose |
|---|--------|------|------|---------------|------|---------|
| 10 | GET | `/organizations/tenants` | `endpoints/organizations.py` | `/api/v1/organizations` | admin | List tenants in admin's organization |
| 11 | GET | `/organizations/tenants/{tenant_id}/stats` | `endpoints/organizations.py` | `/api/v1/organizations` | admin | Tenant aggregate statistics |
| 12 | GET | `/admin/mentors` | `endpoints/admin_mentors.py` | `/api/v1/admin` | admin | List mentors in admin's tenant with activity stats |

**Total: 12 endpoints** (6 mentor, 3 trainee support, 3 admin) — v3.1: +1 trainee status endpoint

---

## 3. Role and Permission Matrix (Endpoint-Level)

| Endpoint | trainee | mentor | instructor | admin |
|----------|---------|--------|------------|-------|
| GET `/mentors/me/trainees` | -- | **YES** | -- | -- |
| GET `/mentors/me/feedback` | -- | **YES** | -- | -- |
| POST `/mentors/me/feedback` | -- | **YES** | -- | -- |
| PUT `/mentors/me/feedback/{id}` | -- | **YES** (own only) | -- | -- |
| GET `/mentors/me/support-requests` | -- | **YES** | -- | -- |
| PUT `/mentors/me/support-requests/{id}/status` | -- | **YES** | -- | -- |
| POST `/support-requests` | **YES** | -- | -- | -- |
| GET `/support-requests/me` | **YES** | -- | -- | -- |
| PUT `/support-requests/{id}/status` | **YES** (own resolved→open only) | -- | -- | -- |
| GET `/organizations/tenants` | -- | -- | -- | **YES** |
| GET `/organizations/tenants/{id}/stats` | -- | -- | -- | **YES** |
| GET `/admin/mentors` | -- | -- | -- | **YES** |

**Authorization implementation**: Each router defines a local dependency factory following the pattern in `users.py`, but with **tenant-scoped role validation** (v3.1):

```python
# Mentor router (v3.1: tenant-scoped)
def require_mentor(current_user: User = Depends(get_current_user)) -> User:
    if not any(
        role.name == "mentor" and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(403, "Mentor role required")
    return current_user

# Admin router (v3.1: tenant-scoped)
def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if not any(
        role.name in ("admin", "hr") and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(403, "Admin or HR role required")
    return current_user

# Trainee router (v3.1: tenant-scoped)
def require_trainee(current_user: User = Depends(get_current_user)) -> User:
    if not any(
        role.name == "trainee" and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(403, "Trainee role required")
    return current_user
```

**v3.1 — Why tenant-scoped**: The `user_role` M2M table has no `tenant_id` column — it links `(user_id, role_id)` only. The `Role` model has `tenant_id` as a required FK, so each role is tenant-scoped at the model level. However, without the `role.tenant_id == current_user.tenant_id` check, a user could satisfy a role check using a role from a different tenant. The existing `require_admin` in `users.py` does NOT include this check — the new Phase 10D factories correct this gap for all new routers. The existing `users.py` check is NOT modified (out of scope), but should be addressed in a future security hardening pass.

---

## 4. Support Request Lifecycle

### State Machine (v3.1 — role annotations added)

| Current State | Allowed Transitions | Who | Endpoint | `resolved_at` Behavior |
|---------------|-------------------|-----|----------|------------------------|
| `open` | -> `in_progress` | Mentor only | `PUT /mentors/me/support-requests/{id}/status` | unchanged (NULL) |
| `in_progress` | -> `resolved` | Mentor only | `PUT /mentors/me/support-requests/{id}/status` | set to `datetime.utcnow()` |
| `in_progress` | -> `open` (revert) | Mentor only | `PUT /mentors/me/support-requests/{id}/status` | unchanged (NULL) |
| `resolved` | -> `closed` | Mentor only | `PUT /mentors/me/support-requests/{id}/status` | unchanged (keeps resolved timestamp) |
| `resolved` | -> `open` (reopen) | Trainee (own ticket only) | `PUT /support-requests/{id}/status` (v3.1) | **cleared to NULL** |
| `closed` | (terminal) | -- | -- | unchanged |

**v3.1 clarification**: Only mentors can move `resolved → closed`. Trainees can ONLY perform `resolved → open` on their own tickets via the dedicated trainee status endpoint. `closed` is a terminal state — no transitions out for any role.

### Backend Status Transition Enforcement (v3.0)

Status transitions are enforced as backend business rules in the **service layer**, not by Pydantic enum validation alone. The service defines an explicit transition map:

```python
ALLOWED_TRANSITIONS: dict[str, list[str]] = {
    "open": ["in_progress"],
    "in_progress": ["resolved", "open"],
    "resolved": ["closed", "open"],
    "closed": [],  # terminal state
}
```

**Validation sequence** (service layer, before any DB mutation):

1. **Transition validity**: `new_status in ALLOWED_TRANSITIONS[current_status]` — rejects with 422 if invalid
2. **Role authorization**: Trainee can only perform `resolved -> open` on own tickets via `PUT /support-requests/{id}/status` (v3.1). Mentor can perform any valid transition on assigned trainee tickets via `PUT /mentors/me/support-requests/{id}/status`.
3. **Tenant isolation**: `request.tenant_id == current_user.tenant_id`
4. **Ownership/assignment**: For mentor — trainee_id must be in mentor's active MentorTrainee set. For trainee — `request.trainee_id == current_user.id`
5. **Side effects**: If new status is `"resolved"` -> set `resolved_at = datetime.utcnow()`. If reopening from `"resolved"` -> clear `resolved_at = None`.
6. **Audit**: Write audit_log entry within the same transaction.

**Rejection responses**:
- Invalid transition (e.g., `open` -> `closed`): `422 Unprocessable Entity` with detail `"Invalid status transition from 'open' to 'closed'"`
- Unauthorized role: `403 Forbidden`
- Wrong tenant: `403 Forbidden`
- Not found / not assigned: `404 Not Found`

### Creation Flow

1. Trainee calls `POST /api/v1/support-requests` with `{ subject, description, priority }`
2. Backend derives `trainee_id` and `tenant_id` from JWT
3. Backend looks up active MentorTrainee rows for this trainee
4. If exactly one active mentor: sets `mentor_id` automatically
5. If zero or multiple: `mentor_id = NULL` (all mentors for this trainee can see it)
6. Status set to `"open"`, `created_at` set to `datetime.utcnow()`
7. AuditLog entry: `action = "support_request.create"`, `resource_id = str(request.id)`, within same transaction

### Resolution Flow

1. Mentor calls `PUT /mentors/me/support-requests/{id}/status` with `{ "status": "resolved" }`
2. Backend validates transition rules (see sequence above)
3. Sets `status = "resolved"`, `resolved_at = datetime.utcnow()`, `updated_at` auto-set by ORM
4. AuditLog entry: `action = "support_request.status_update"`, `resource_id = str(request.id)`, within same transaction

---

## 5. Mentor-Trainee Assignment Lifecycle

### Current Phase (10D)

```
Admin runs seed script
        |
        v
  MentorTrainee row created (idempotent)
  (qa.mentor@qatesting.com -> qa.trainee@qatesting.com)
        |
        v
  Mentor endpoints resolve "my trainees" from this table
```

**Population method**: Seed script only. The `seed_e2e_test_users.py` script will be extended to create MentorTrainee records after creating users, using the find-reactivate-create pattern described in DQ-2.

### Future Phase (documented, not implemented)

```
Admin calls POST /api/v1/admin/mentor-assignments
        |
        v
  MentorTrainee row created (or is_active toggled)
        |
        v
  Mentor sees new trainee in GET /mentors/me/trainees
```

**Not built in Phase 10D**. The admin mentors page (`/admin/mentors`) is read-only — it lists mentors but does not assign them. Assignment management is a future admin workflow.

### Deactivation (v3.1 — support request behavior clarified)

- Set `is_active = false` on the MentorTrainee row
- Row is preserved (never hard-deleted) for audit trail
- Deactivated relationships are excluded from all queries by default

**v3.1 — Support request behavior when MentorTrainee becomes inactive**:

1. **Previous mentor loses access**: The deactivated mentor can NO longer access the trainee's support requests via `GET /mentors/me/support-requests` — the inactive MentorTrainee relationship is excluded from the active-trainee query.
2. **Tickets with `mentor_id` set**: Support requests that reference the deactivated mentor's `mentor_id` are NOT orphaned. Any OTHER active mentor of that trainee (via a different active MentorTrainee row) can access and manage those tickets. The `mentor_id` on the support request is not cleared on deactivation.
3. **No active mentor exists**: If the trainee has zero active mentor relationships, their tickets remain visible to the trainee via `GET /support-requests/me`. Tickets are accessible again when a new MentorTrainee relationship is created (or reactivated) for that trainee.
4. **Trainee self-service**: The trainee can always view their own tickets via `GET /support-requests/me` and reopen resolved tickets via `PUT /support-requests/{id}/status` regardless of mentor relationship status.

---

## 6. Migration Plan

### File: `backend/alembic/versions/005_mentor_support_tables.py`

**Revision**: `005`
**Down revision**: `004` (actual Alembic revision chain: 001 -> 002 -> 003 -> 004 -> 005)

Upgrade and downgrade SQL: see DQ-5 above.

---

## 7. Pydantic Schemas

### 7.1 Mentor Schemas (`backend/app/schemas/mentor.py`)

```python
from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import datetime

# --- Trainee response ---
class ProgressSummary(BaseModel):
    enrolled_paths: int = 0
    completed_courses: int = 0
    pending_assignments: int = 0
    average_score: float = 0.0

class TraineeResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    department: Optional[str] = None
    avatar_url: Optional[str] = None
    assigned_at: datetime
    is_active: bool
    progress_summary: ProgressSummary

    model_config = {"from_attributes": True}

# --- Feedback ---
class MentorFeedbackCreate(BaseModel):
    trainee_id: int
    feedback_type: str = Field(..., pattern="^(progress|recommendation|general)$")
    content: str = Field(..., min_length=1, max_length=5000)
    is_private: bool = False

class MentorFeedbackUpdate(BaseModel):
    feedback_type: Optional[str] = Field(None, pattern="^(progress|recommendation|general)$")
    content: Optional[str] = Field(None, min_length=1, max_length=5000)
    is_private: Optional[bool] = None

    # v3.1: Reject empty update payloads (all fields None)
    @model_validator(mode="after")
    def check_not_empty(self) -> "MentorFeedbackUpdate":
        if all(v is None for v in (self.feedback_type, self.content, self.is_private)):
            raise ValueError("At least one field must be provided for update")
        return self

class MentorFeedbackResponse(BaseModel):
    id: int
    mentor_id: Optional[int] = None
    mentor_name: Optional[str] = None
    trainee_id: int
    trainee_name: str
    feedback_type: str
    content: str
    is_private: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

# --- Support requests (mentor view) ---
class SupportRequestResponse(BaseModel):
    id: int
    trainee_id: int
    trainee_name: str
    subject: str
    description: str
    priority: str
    status: str
    created_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class SupportRequestStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(open|in_progress|resolved|closed)$")
```

**v3.0 changes**: `mentor_name` changed from `str` to `Optional[str] = None` to safely handle deleted mentors (ON DELETE SET NULL). `mentor_name` and `trainee_name` are explicitly constructed in the service layer via User joins — they are NOT `from_attributes` auto-mapped ORM fields.

### 7.2 Support Request Schemas (`backend/app/schemas/support.py`)

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class SupportRequestCreate(BaseModel):
    subject: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1, max_length=5000)
    priority: str = Field("normal", pattern="^(low|normal|high|urgent)$")

class SupportRequestTraineeResponse(BaseModel):
    id: int
    subject: str
    description: str
    priority: str
    status: str
    mentor_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
```

### 7.3 Organization Schemas (`backend/app/schemas/organization.py`)

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TenantResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    is_active: bool
    max_users: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class TenantStatsResponse(BaseModel):
    tenant_id: int
    tenant_name: str
    total_users: int
    active_users: int
    total_courses: int
    total_learning_paths: int
    total_documents: int = 0
```

**v3.0 changes**: `subdomain` renamed to `slug` to match the actual `Tenant.slug` model field. `settings` field removed — `Tenant` model has no `settings` column. `max_users` added (exists on model). Frontend integration will map `slug` -> `subdomain` in the service layer.

### 7.4 Admin Schemas (`backend/app/schemas/admin.py`)

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MentorOverviewResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    department: Optional[str] = None
    assigned_trainees: int = 0
    active_trainees: int = 0
    pending_reviews: int = 0
    feedback_given_this_month: int = 0
    last_active_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
```

---

## 8. Endpoint API Contracts (Detailed)

### 8.0 Pagination Specification (v3.1 — validation rules added)

All collection endpoints accept the following query parameters:

| Parameter | Type | Default | Validation | Description |
|-----------|------|---------|------------|-------------|
| `skip` | int | 0 | `skip >= 0` — reject negative values with 422 | Number of records to skip |
| `limit` | int | 100 | `1 <= limit <= 100` — reject `limit < 1` with 422, **cap** `limit > 100` silently to 100 | Maximum records to return |

**v3.1 validation behavior**:
- `skip < 0` → `422 Unprocessable Entity` with detail `"skip must be >= 0"`
- `limit < 1` → `422 Unprocessable Entity` with detail `"limit must be >= 1"`
- `limit > 100` → silently capped to 100 (no error). This is consistent with BaseRepository's existing default of `limit: int = 100`.
- These validations are applied consistently across ALL collection endpoints listed below.

**Default sorting per endpoint**:

| Endpoint | Primary Sort | Secondary Sort (v3.1) |
|----------|-------------|----------------------|
| GET `/mentors/me/trainees` | `assigned_at DESC` (most recently assigned first) | `mentor_trainee.id ASC` |
| GET `/mentors/me/feedback` | `created_at DESC` (newest first) | `mentor_feedback.id ASC` |
| GET `/mentors/me/support-requests` | `created_at DESC` (newest first) | `support_request.id ASC` |
| GET `/support-requests/me` | `created_at DESC` (newest first) | `support_request.id ASC` |
| GET `/organizations/tenants` | `name ASC` (alphabetical) | `tenant.id ASC` |
| GET `/admin/mentors` | `full_name ASC` (alphabetical) | `user.id ASC` |

**v3.1 — Stable secondary sort**: When multiple records share the same primary sort value (e.g., same `created_at` timestamp), the secondary sort by record `id ASC` ensures deterministic, stable pagination. Without this, records with identical primary sort values may appear on different pages across requests.

### 8.1 GET `/mentors/me/trainees`

Returns trainees assigned to the authenticated mentor with computed progress summaries.

**Serves pages**: `/mentor/trainees` and `/mentor/progress` (both call `getTrainees()`)

**Authorization**: Mentor role required. Only returns trainees from same tenant.

**Query params**: `skip: int = 0`, `limit: int = 100`

**Response** `200 OK`: `TraineeResponse[]` (see schema 7.1)

**Progress summary computation**:
- `enrolled_paths`: Count of `LearningPathEnrollment` where `user_id = trainee.id` and `status = "ENROLLED"` (EnrollmentStatus enum value)
- `completed_courses`: Count of `CourseEnrollment` where `user_id = trainee.id` and `status = "COMPLETED"` (EnrollmentStatus enum value)
- `pending_assignments`: Count of `UserAssignment` where `user_id = trainee.id` and `is_submitted = False` (actual boolean field — not status string)
- `average_score`: Average of `UserAssessment.score` where `user_id = trainee.id` and `score IS NOT NULL`. Note: `score` is `Integer` in the model — cast to float for the response.

**v3.2 — Tenant-scoped aggregate queries**: All progress summary aggregates MUST include explicit `tenant_id` filtering in addition to `user_id`:
- `enrolled_paths`: `WHERE user_id = trainee.id AND tenant_id = current_user.tenant_id`
- `completed_courses`: `WHERE user_id = trainee.id AND tenant_id = current_user.tenant_id`
- `pending_assignments`: `WHERE user_id = trainee.id AND tenant_id = current_user.tenant_id`
- `average_score`: `WHERE user_id = trainee.id AND tenant_id = current_user.tenant_id`

Although `user_id` is globally unique in the User table, explicit tenant filtering provides defense-in-depth and ensures the aggregate queries cannot inadvertently cross tenant boundaries even if data integrity issues exist.

**v3.0 changes**: `pending_assignments` computation corrected from `status = "pending"` to `is_submitted = False` (UserAssignment.status default is `"assigned"`, not `"pending"`). `average_score` notes score is Integer. Enrollment status values corrected to match `EnrollmentStatus` enum (`ENROLLED`, `COMPLETED`, `DROPPED`). Pagination params added.

### 8.2 GET `/mentors/me/feedback`

Returns all feedback entries created by the authenticated mentor.

**Serves page**: `/mentor/feedback`

**Query params**: `skip: int = 0`, `limit: int = 100`

**Response** `200 OK`: `MentorFeedbackResponse[]` (see schema 7.1)

`mentor_name` and `trainee_name` resolved via User joins in the service layer. If `mentor_id IS NULL` (deleted mentor), `mentor_name` returns `None`. The service must use an outer join on the mentor User relationship.

### 8.3 POST `/mentors/me/feedback`

Creates a new feedback entry. `mentor_id` and `tenant_id` derived from JWT.

**Request**: `MentorFeedbackCreate` (see schema 7.1)

**Validation**:
- `trainee_id` must be in mentor's active MentorTrainee set
- `feedback_type` must be `progress`, `recommendation`, or `general`
- `content` non-empty, max 5000 chars

**Response** `201 Created`: `MentorFeedbackResponse`
**Audit**: Writes `audit_log` entry with `action = "feedback.create"`, `resource_type = "mentor_feedback"`, `resource_id = str(feedback.id)` — within the same DB transaction as the INSERT.

### 8.4 PUT `/mentors/me/feedback/{feedback_id}` (v3.1 — validation tightened)

Updates an existing feedback entry. Only the creating mentor can edit.

**Request**: `MentorFeedbackUpdate` (see schema 7.1) — partial update, all fields optional

**Validation**:
- Feedback must exist and `mentor_id == current_user.id`
- Same tenant
- Cannot change `trainee_id`
- **v3.1 — Empty payload rejection**: If all fields in the update payload are `None` (no actual changes), the `MentorFeedbackUpdate` schema's `@model_validator` rejects the request with `422 Unprocessable Entity` and detail `"At least one field must be provided for update"`. This is enforced at the Pydantic validation layer, before the service is called.
- **v3.1 — Explicit NULL handling**: `content` and `feedback_type` are NOT NULL columns in the database. The schema uses `Optional[str]` to allow omission (partial update), but a client sending `{"content": null}` explicitly would set `content = None` in the Pydantic model — which the service layer must skip during the update (only apply fields that are not `None`). This preserves the partial-update pattern: omitted fields are unchanged, `None` values are skipped (not written to NOT NULL columns).

**Response** `200 OK`: `MentorFeedbackResponse`
**Audit**: Writes `audit_log` entry with `action = "feedback.update"`, `resource_type = "mentor_feedback"`, `resource_id = str(feedback.id)` — within the same DB transaction.

### 8.5 GET `/mentors/me/support-requests`

Returns support requests from trainees assigned to the authenticated mentor.

**Serves page**: `/mentor/support`

**Query params**: `skip: int = 0`, `limit: int = 100`, `status: Optional[str] = None` (optional filter)

**Response** `200 OK`: `SupportRequestResponse[]` (see schema 7.1)

**Scope**: Only requests where `trainee_id` is in mentor's active MentorTrainee set AND `tenant_id == current_user.tenant_id`.

**v3.1 — Deactivation behavior**: If a MentorTrainee relationship becomes inactive, the previous mentor can no longer see that trainee's support requests through this endpoint (the inactive relationship is excluded from the active-trainee query). Support requests with `mentor_id` pointing to the deactivated mentor remain accessible to any other active mentor of the same trainee. See Section 5 for full deactivation rules.

### 8.6 PUT `/mentors/me/support-requests/{request_id}/status`

Updates status of a support request. Status transitions are validated as backend business rules (see Section 4).

**Request**: `SupportRequestStatusUpdate` (see schema 7.1)

**Validation sequence** (see Section 4 for full detail):
1. Request must exist and belong to same tenant
2. Trainee must be in mentor's active MentorTrainee set
3. Status transition must be valid per `ALLOWED_TRANSITIONS` map
4. Side effects applied (`resolved_at` set/cleared as appropriate)
5. Audit log written within same transaction

**Response** `200 OK`: `SupportRequestResponse`
**Error responses**: `404` (not found/not assigned), `403` (wrong tenant/role), `422` (invalid transition)

### 8.7 POST `/support-requests`

Trainee creates a support request.

**Request**: `SupportRequestCreate` (see schema 7.2)

**Auto-assignment**: Looks up active MentorTrainee for this trainee. If one mentor, assigns automatically. Otherwise `mentor_id = NULL`.

**Response** `201 Created`: `SupportRequestTraineeResponse`
**Audit**: Writes `audit_log` entry with `action = "support_request.create"`, `resource_id = str(request.id)` — within same transaction.

### 8.8 GET `/support-requests/me`

Trainee lists own support requests.

**Query params**: `skip: int = 0`, `limit: int = 100`

**Response** `200 OK`: `SupportRequestTraineeResponse[]`

**Scope**: Only requests where `trainee_id == current_user.id` AND `tenant_id == current_user.tenant_id`.

### 8.9 PUT `/support-requests/{request_id}/status` (v3.1 — trainee reopen)

Trainee reopens own resolved support request. This is the ONLY status transition available to trainees.

**File**: `backend/app/api/v1/endpoints/support_requests.py`

**Auth**: `require_trainee` (tenant-scoped, see Section 3)

**Request**:
```json
{
    "status": "open"
}
```

**Validation sequence**:
1. Support request must exist: `404 Not Found` if not
2. `request.tenant_id == current_user.tenant_id`: `403 Forbidden` if mismatch
3. `request.trainee_id == current_user.id`: `403 Forbidden` if not own ticket (detail: `"Can only reopen own tickets"`)
4. Current status must be `"resolved"`: `422 Unprocessable Entity` if not (detail: `"Can only reopen resolved tickets"`)
5. Requested status must be `"open"`: `422 Unprocessable Entity` if trainee attempts any other transition (detail: `"Trainees can only reopen tickets"`)

**Side effects**:
- Sets `status = "open"`
- Clears `resolved_at = None`
- Sets `updated_at = datetime.utcnow()` (ORM `onupdate`)

**Response** `200 OK`: `SupportRequestTraineeResponse`
**Audit**: Writes `audit_log` entry with `action = "support_request.reopen"`, `resource_type = "support_request"`, `resource_id = str(request.id)`, `user_id = current_user.id` — within same transaction.

### 8.10 GET `/organizations/tenants`

Returns all tenants in the admin's organization.

**Serves page**: `/admin/organizations` (tenant list)

**Query params**: `skip: int = 0`, `limit: int = 100`

**Response** `200 OK`: `TenantResponse[]` (see schema 7.3)

**Scope**: Tenants where `tenant.organization_id == current_user.tenant.organization_id`. Requires eager loading of `current_user.tenant` relationship to access `organization_id`.

**v3.1 — NULL `organization_id` defensive behavior**: Although `Tenant.organization_id` is `Mapped[int]` (NOT nullable in the current model), the service must handle the edge case defensively:
- If `current_user.tenant.organization_id` is a valid int: query `WHERE tenant.organization_id == org_id` (normal multi-tenant)
- If `current_user.tenant.organization_id` is NULL or cannot be resolved: return **only** `[current_user.tenant]` as a single-item list. NEVER execute `WHERE organization_id IS NULL` — this would leak all tenants with NULL org IDs across unrelated organizations.
- This prevents data leakage if a future migration or data issue introduces a NULL `organization_id`.

**v3.2 — Tenant relationship failure behavior**: If the authenticated user's tenant cannot be resolved at all (e.g., `current_user.tenant` is `None` due to a stale FK or deleted tenant), reject the request with `403 Forbidden` and detail `"Unable to resolve tenant for current user"`. This is a fail-safe — normal operation should never reach this state, but the endpoint must not proceed without a valid tenant context.

### 8.11 GET `/organizations/tenants/{tenant_id}/stats`

Returns aggregate stats for a specific tenant.

**Serves page**: `/admin/organizations` (stats card)

**Response** `200 OK`: `TenantStatsResponse` (see schema 7.3)

**Computation**:
- `total_users`: Count of `User` where `tenant_id` matches
- `active_users`: Count of `User` where `tenant_id` matches AND `is_active = true`
- `total_courses`: Count of `Course` where `tenant_id` matches
- `total_learning_paths`: Count of `LearningPath` where `tenant_id` matches
- `total_documents`: Count of `Document` where `tenant_id` matches

**Validation**: Requested `tenant_id` must share `organization_id` with admin's tenant. Returns 403 if organization mismatch.

**v3.1 — NULL `organization_id` defensive behavior**: If `current_user.tenant.organization_id` is NULL or cannot be resolved, only allow stats for `tenant_id == current_user.tenant_id` (the admin's own tenant). Reject any other `tenant_id` with 403. This is consistent with the tenant listing behavior in Section 8.10.

**v3.2 — Tenant relationship failure behavior**: If `current_user.tenant` cannot be resolved (None), reject the request with `403 Forbidden` and detail `"Unable to resolve tenant for current user"`. This matches the behavior in Section 8.10 — both endpoints share the same fail-safe.

### 8.12 GET `/admin/mentors`

Returns all mentor-role users in the admin's tenant with activity stats.

**Serves page**: `/admin/mentors`

**File**: `backend/app/api/v1/endpoints/admin_mentors.py`

**Query params**: `skip: int = 0`, `limit: int = 100`

**Response** `200 OK`: `MentorOverviewResponse[]` (see schema 7.4)

**Computation**:
- `assigned_trainees`: Count of `MentorTrainee` where `mentor_id = user.id` AND `tenant_id = current_user.tenant_id`
- `active_trainees`: Count of `MentorTrainee` where `mentor_id = user.id` AND `tenant_id = current_user.tenant_id` AND `is_active = true`
- `pending_reviews`: Count of `UserAssignment` where `user_id` is in mentor's active trainee set AND `tenant_id = current_user.tenant_id` AND `is_submitted = True` AND `is_graded = False` (submitted but not yet graded)
- `feedback_given_this_month`: Count of `MentorFeedback` where `mentor_id = user.id` AND `tenant_id = current_user.tenant_id` AND `created_at` within current calendar month
- `last_active_at`: Most recent of (last feedback `created_at`, last support request `updated_at`) or `user.last_login`

**v3.2 — Tenant-scoped aggregate queries**: All mentor activity aggregates include explicit `tenant_id = current_user.tenant_id` filtering. This provides defense-in-depth beyond the implicit tenant scoping from the mentor role check. The `last_active_at` computation uses the same tenant-filtered feedback and support request queries.

**v3.0 changes**: `pending_reviews` computation corrected from `status = "pending"` to `is_submitted = True AND is_graded = False`. Router file explicitly specified as `admin_mentors.py`. Pagination params added.

---

## 9. File Plan

### New Files (17)

| File | Purpose |
|------|---------|
| `backend/app/models/mentor.py` | MentorTrainee, MentorFeedback models |
| `backend/app/models/support.py` | SupportRequest model |
| `backend/app/schemas/mentor.py` | Trainee, Feedback schemas |
| `backend/app/schemas/support.py` | SupportRequestCreate, SupportRequestTraineeResponse |
| `backend/app/schemas/organization.py` | Tenant, TenantStats schemas |
| `backend/app/schemas/admin.py` | MentorOverview schema |
| `backend/app/repositories/mentor.py` | MentorTraineeRepository, MentorFeedbackRepository |
| `backend/app/repositories/support.py` | SupportRequestRepository |
| `backend/app/repositories/organization.py` | TenantRepository (read-only) |
| `backend/app/services/mentor.py` | MentorService (trainees, feedback, progress) |
| `backend/app/services/support.py` | SupportService (with status transition enforcement) |
| `backend/app/services/organization.py` | OrganizationService (tenant listing, stats) |
| `backend/app/api/v1/endpoints/mentors.py` | Mentor API router (6 endpoints) |
| `backend/app/api/v1/endpoints/support_requests.py` | Trainee support request router (3 endpoints — v3.1: added PUT status) |
| `backend/app/api/v1/endpoints/organizations.py` | Organization/tenant API router (2 endpoints) |
| `backend/app/api/v1/endpoints/admin_mentors.py` | Admin mentors API router (1 endpoint) |
| `backend/alembic/versions/005_mentor_support_tables.py` | Migration for 3 new tables |

**v3.0 change**: Added `admin_mentors.py` (was missing — Finding 6). File count increased from 16 to 17.

### Modified Files (6) — v3.3: added auth dependencies

| File | Change |
|------|--------|
| `backend/app/auth/dependencies.py` | Add tenant-scoped role factories: `require_mentor_scoped()`, `require_admin_scoped()`, `require_trainee_scoped()`. Existing `require_role()` remains unchanged. |
| `backend/app/models/__init__.py` | Register MentorTrainee, MentorFeedback, SupportRequest |
| `backend/app/api/v1/router.py` | Add mentors, support_requests, organizations, admin_mentors routers |
| `backend/scripts/seed_e2e_test_users.py` | Add idempotent MentorTrainee + seed feedback + support request data |
| `frontend/src/services/mentorService.ts` | Replace stubs with real API calls |
| `frontend/src/services/adminService.ts` | Replace stubs with real API calls (map `slug` -> `subdomain`) |

**v3.3 change**: Added `backend/app/auth/dependencies.py` to modified files. The existing `require_role()` function (lines 67-78) lacks tenant scoping. Rather than modify an existing function that may be used elsewhere, Phase 10D will ADD three new tenant-scoped factory functions. All 12 Phase 10D endpoints will use the new scoped dependencies. Existing endpoints using `require_role()` remain unaffected.

**Total: 17 new files + 6 modified files = 23 files**

---

## 10. Frontend Integration Plan

### mentorService.ts — Replace 5 Stubs

| Stub Method | Replace With |
|-------------|--------------|
| `getTrainees(tenantId)` | `GET /api/v1/mentors/me/trainees` (drop `tenantId` param — derived from JWT) |
| `getFeedback(tenantId)` | `GET /api/v1/mentors/me/feedback` |
| `addFeedback(tenantId, data)` | `POST /api/v1/mentors/me/feedback` |
| `getSupportRequests(tenantId)` | `GET /api/v1/mentors/me/support-requests` |
| `getStats(tenantId)` | Computed client-side from trainees data (no dedicated endpoint) |

### adminService.ts — Replace 3 Stubs

| Stub Method | Replace With | Notes |
|-------------|--------------|-------|
| `getTenants()` | `GET /api/v1/organizations/tenants` | Map response `slug` -> frontend `subdomain` field |
| `getTenantStats(tenantId)` | `GET /api/v1/organizations/tenants/{id}/stats` | |
| `getMentors(tenantId)` | `GET /api/v1/admin/mentors` | |

**Frontend field mapping**: The backend `TenantResponse.slug` maps to the frontend `Tenant.subdomain` interface field. The `adminService.getTenants()` method will perform this mapping when transforming the API response.

---

## 11. Security Requirements

| Requirement | Implementation |
|-------------|----------------|
| JWT-derived identity | All endpoints use `get_current_user()` — never trust client `user_id`/`tenant_id` |
| Role enforcement | Mentor: `require_mentor()`. Admin: `require_admin()`. Trainee: `require_trainee()`. **v3.1**: All role checks are tenant-scoped — verify `role.tenant_id == current_user.tenant_id` to prevent cross-tenant role exploitation (see Section 3 auth code). |
| Tenant isolation | Every query filters by `current_user.tenant_id`. Cross-tenant access returns 403 |
| Organization isolation | Admin org endpoints filter by `current_user.tenant.organization_id` |
| Mentor-trainee scope | Mentor can only access trainees in their active MentorTrainee set |
| Input validation | Pydantic v2 schemas with `Field` constraints, regex patterns for enums |
| Status transition validation | Backend business rules in service layer — not Pydantic-only (Section 4) |
| Safe errors | No internal details in error responses. Standard HTTPException messages |
| Transactional audit logging | Audit log writes and data mutations occur within the same DB transaction — `session.add(audit_entry)` before `session.commit()`. No partial state if either fails. |
| No credential exposure | No passwords, tokens, or secrets in responses |
| Feedback privacy | `is_private` flag controls visibility. Private feedback NEVER exposed to trainees — not now, not when deferred trainee endpoint is built |
| Audit resource_id type | `AuditLog.resource_id` is `String(255)` — all audit writes must cast IDs: `str(feedback.id)` |

---

## 12. Implementation Order

1. **Models + Migration** — Create 3 new ORM models in `models/mentor.py` and `models/support.py`. Write Alembic migration `005`. Register in `models/__init__.py`.
2. **Schemas** — Pydantic request/response schemas in 4 files.
3. **Repositories** — Data access layer for MentorTrainee, MentorFeedback, SupportRequest, Tenant.
4. **Services** — Business logic layer (mentor, support with transition enforcement, organization).
5. **Mentor API Router** — 6 endpoints in `endpoints/mentors.py`.
6. **Trainee Support Router** — 3 endpoints in `endpoints/support_requests.py` (v3.1: added PUT status).
7. **Admin API Routers** — 2 endpoints in `endpoints/organizations.py` + 1 endpoint in `endpoints/admin_mentors.py`.
8. **Router registration** — Add all 4 new routers to `router.py`.
9. **Seed data** — Extend `seed_e2e_test_users.py` with idempotent MentorTrainee, feedback, support request records.
10. **Backend tests** — Positive + negative tests (see test plan below).
11. **Frontend integration** — Replace stubs in `mentorService.ts` and `adminService.ts`.
12. **Regression testing** — Full suite (pytest, TypeScript, Next.js build).

### Test Plan

#### Positive Tests

| Test Area | Cases |
|-----------|-------|
| Mentor trainees | List assigned trainees, verify progress summaries |
| Mentor feedback CRUD | Create, list, update feedback |
| Support request lifecycle | Create, list, status transitions (open -> in_progress -> resolved -> closed) |
| Trainee support self-view | Create and list own requests |
| Trainee ticket reopen (v3.1) | Trainee reopens own resolved ticket via PUT `/support-requests/{id}/status`, verify `resolved_at` cleared to NULL, status returns to `open` |
| Organization tenants | List tenants, get stats |
| Admin mentors | List mentors with activity stats |

#### Negative Tests (v3.0)

| Test Area | Cases |
|-----------|-------|
| Cross-tenant access | Mentor from tenant A cannot access trainees from tenant B. Admin from org A cannot see tenants from org B. |
| Unauthorized roles | Trainee cannot call mentor endpoints. Mentor cannot call admin endpoints. No role returns 401. |
| Unrelated mentors | Mentor cannot view/create feedback for trainees not in their MentorTrainee set. Mentor cannot update status on support requests from non-assigned trainees. |
| Private feedback | (Deferred endpoint) When built, verify private feedback is excluded from trainee response. Test that `is_private = True` feedback never appears in any trainee-visible response. |
| Invalid status transitions | `open` -> `closed` rejected (422). `closed` -> anything rejected (422). Trainee can only do `resolved` -> `open`, not other transitions. |
| Invalid input | Empty subject/content rejected. Invalid priority/feedback_type rejected. `limit > 100` capped. |
| Deleted mentor | Feedback for deleted mentor returns `mentor_name: null`, not 500. |
| Trainee reopen restrictions (v3.1) | Trainee cannot reopen another trainee's ticket (403). Trainee cannot close a ticket (422). Trainee cannot reopen an `open` or `in_progress` ticket (422). Trainee cannot perform `resolved → closed` (422). |
| NULL organization_id (v3.1) | If org_id is NULL, tenant listing returns only own tenant (never `WHERE org_id IS NULL`). Stats endpoint only allows own tenant_id when org_id is NULL. |
| Cross-tenant role check (v3.1) | User with mentor role from tenant A cannot access mentor endpoints while authenticated against tenant B. Verify `role.tenant_id == current_user.tenant_id` is enforced. |
| Pagination validation (v3.1) | `skip = -1` rejected with 422. `limit = 0` rejected with 422. `limit = 200` silently capped to 100. Secondary sort ensures stable page ordering when primary sort values match. |
| Empty update payload (v3.1) | PUT feedback with `{}` or `{"feedback_type": null, "content": null, "is_private": null}` rejected with 422. Partial update with one valid field succeeds. |
| Deactivated mentor access (v3.1) | Deactivated mentor cannot access trainee's support requests. Another active mentor of the same trainee CAN access those requests. Trainee can still view own requests after mentor deactivation. |

---

## 13. Exclusions (What This Phase Does NOT Include)

| Excluded Item | Reason |
|---------------|--------|
| Creating/updating/deleting tenants | Admin organizations page has disabled "Add Tenant" button — read-only |
| Admin mentor-assignment workflow | `POST /admin/mentor-assignments` — documented for future, not built |
| Trainee feedback viewing | No frontend page exists for `/trainee/feedback`. `GET /api/v1/feedback/me` explicitly deferred. |
| Admin feedback viewing | No admin endpoint for `GET /api/v1/admin/feedback`. Explicitly deferred from Phase 10D — admin R permission removed from matrix. |
| Admin support request viewing | No admin endpoint for `GET /api/v1/admin/support-requests`. Explicitly deferred from Phase 10D — admin R permission removed from matrix. |
| Support request detail page | `/mentor/support/{id}` page doesn't exist yet |
| `getTraineeProgress()` detailed view | Uses same `getTrainees()` data — no separate endpoint needed |
| `getPendingAssignmentReviews()` | Existing assignment grading endpoints work; mentor can use those |
| `getStats()` in mentorService | Computed client-side from trainees response |
| `getActivity()` in mentorService | Activity feed deferred to future phase |
| Microsoft Teams integration | Explicitly excluded per security constraints |

---

## 14. Repository Verification Report (v3.2, extended v3.3)

A comprehensive verification was performed against the actual codebase to confirm the design aligns with repository reality. All 18 verification items matched (14 original + 4 aggregate-query models added in v3.3).

### Verification Results

| # | Item | Design Says | Actual Codebase | Status |
|---|------|-------------|-----------------|--------|
| 1 | `Tenant.organization_id` nullability | `Mapped[int]` — NOT nullable | `Mapped[int]` with `ForeignKey(..., ondelete="CASCADE")` | ✅ MATCHES |
| 2 | `Tenant.slug` field name | `slug` (not `subdomain`) | `slug: Mapped[str]` with `String(100)`, unique | ✅ MATCHES |
| 3 | `user_role` M2M columns | `(user_id, role_id)` only, no `tenant_id` | Confirmed: `Table("user_role", ...)` with PK on user_id, role_id only | ✅ MATCHES |
| 4 | `Role.tenant_id` exists | Yes, FK to tenant | `tenant_id: Mapped[int]` with FK to tenant.id | ✅ MATCHES |
| 5 | `AuditLog.resource_id` type | `String(255)` | `resource_id: Mapped[Optional[str]]` with `String(255)` | ✅ MATCHES |
| 6 | `AuditLog.created_at` | `default=datetime.utcnow`, indexed | Confirmed with `index=True` | ✅ MATCHES |
| 7 | `UserAssignment.status` default | `"assigned"` | `default="assigned"` | ✅ MATCHES |
| 8 | `UserAssignment.is_submitted` | Boolean, `default=False` | `is_submitted: Mapped[bool]` with `default=False` | ✅ MATCHES |
| 9 | `UserAssessment.score` type | `Integer` (not nullable Float) | `score: Mapped[int]` — Integer, NOT nullable | ✅ MATCHES |
| 10 | `EnrollmentStatus` values | ENROLLED, COMPLETED, DROPPED | Enum with exactly these 3 values | ✅ MATCHES |
| 11 | Alembic migration head | `004` | `004_notification_tables.py`, revision `'004'` | ✅ MATCHES |
| 12 | Database session pattern | Async, `get_session()` yields `AsyncSession` | `async_sessionmaker` with `AsyncSession`, async generator | ✅ MATCHES |
| 13 | `BaseRepository.get_all` | `skip=0, limit=100` defaults | Confirmed: `skip: int = 0, limit: int = 100` | ✅ MATCHES |
| 14 | `require_role` lacks tenant scoping | Yes — name-only check | `any(role.name == required_role ...)` with no tenant check | ✅ MATCHES (gap confirmed) |
| 15 | `LearningPathEnrollment.tenant_id` | Has `tenant_id` FK | `Column(Integer, ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False, index=True)` at line 57 | ✅ MATCHES |
| 16 | `CourseEnrollment.tenant_id` | Has `tenant_id` FK | `Column(Integer, ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False, index=True)` at line 30 | ✅ MATCHES |
| 17 | `UserAssignment.tenant_id` | Has `tenant_id` FK | `Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))` at line 48 | ✅ MATCHES |
| 18 | `UserAssessment.tenant_id` | Has `tenant_id` FK | `Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))` at line 75 | ✅ MATCHES |

**v3.3 addition (items 15-18)**: Verified that all four models used in Section 8.1 and 8.12 aggregate queries have `tenant_id` columns. This confirms the v3.2 tenant-scoped aggregate query corrections (`AND tenant_id = current_user.tenant_id`) are valid and can be implemented as designed.

### File Paths Verified

| Model/Module | Actual Path |
|--------------|-------------|
| Tenant, Organization | `backend/app/models/organization.py` |
| User, Role, `user_role` M2M | `backend/app/models/user.py` |
| AuditLog | `backend/app/models/audit.py` |
| UserAssignment | `backend/app/models/assignment.py` |
| UserAssessment | `backend/app/models/assessment.py` |
| EnrollmentStatus, CourseEnrollment, LearningPathEnrollment | `backend/app/models/enrollment.py` |
| Alembic migrations | `backend/alembic/versions/001_*.py` through `004_*.py` |
| Database session | `backend/app/database.py` |
| BaseRepository | `backend/app/repositories/base.py` |
| Auth dependencies | `backend/app/auth/dependencies.py` |

### Additional Observations

1. **Enrollment models use legacy Column() style** — `CourseEnrollment` and `LearningPathEnrollment` use `Column()` instead of `Mapped[]` annotations. This is a style difference only; functionally equivalent. The new Phase 10D models should use `Mapped[]` for consistency with the majority of the codebase.

2. **UserAssignment.score vs UserAssessment.score** — `UserAssignment.score` is `Float` (nullable), while `UserAssessment.score` is `Integer` (not nullable). These are two different models with different types. The v3.0 correction 7g correctly noted this for `UserAssessment`.

**Conclusion**: No discrepancies found between the v3.1 design and the actual repository. The design accurately reflects the codebase state.

---

## Approval Request

**Please review the final v3.3 design above and confirm before implementation begins.**

### Changes from v3.2 to v3.3 (4 fifth-round corrections)

1. **Finding v3.3-1 — Aggregate query models tenant_id verification**: Verified that all four models used in tenant-scoped aggregate queries (Section 8.1 and 8.12) have `tenant_id` columns. Added verification items 15-18 to Section 14: `LearningPathEnrollment.tenant_id` (enrollment.py:57), `CourseEnrollment.tenant_id` (enrollment.py:30), `UserAssignment.tenant_id` (assignment.py:48), `UserAssessment.tenant_id` (assessment.py:75). Confirms v3.2 aggregate query corrections are valid.

2. **Finding v3.3-2 — Tenant-scoped authorization dependency location**: Identified `backend/app/auth/dependencies.py` as the file where new tenant-scoped authorization factories will be implemented. Design approach: ADD new scoped factory functions (`require_role_scoped`, `require_mentor_scoped`, `require_admin_scoped`) rather than modifying existing `require_role()`. This preserves backward compatibility with existing endpoints while enabling tenant-aware role checks for Phase 10D. Added to Section 9 Modified Files.

3. **Finding v3.3-3 — Seed lookup stability**: Replaced fragile first-50-character content prefix with stable `[SEED-FB-001]` identifier prefix pattern for MentorFeedback seed lookup. SupportRequest seeds already use unique subject which is stable. Added concurrency limitation caveat: lookup-first seeding is NOT concurrency-safe without database constraints; safe only for sequential CLI/migration execution.

4. **Finding v3.3-4 — File count correction**: Updated Section 9 Modified Files from 5 to 6 (added `backend/app/auth/dependencies.py`). Updated total files from 22 to 23.

### Changes from v3.1 to v3.2 (5 fourth-round corrections)

1. **Finding v3.2-1 — Missing Pydantic `model_validator` import**: Added `model_validator` to the import statement in Section 7.1 schema examples. The `MentorFeedbackUpdate` class uses `@model_validator(mode="after")` but the import was missing. Applied to Section 7.1.

2. **Finding v3.2-2 — Idempotent seed operations for MentorFeedback and SupportRequest**: Added detailed find-or-create patterns with deterministic lookup keys. MentorFeedback uses `(tenant_id, mentor_id, trainee_id, feedback_type, content_prefix)`. SupportRequest uses `(tenant_id, trainee_id, subject)`. Guarantees: no duplicates on re-run, existing records never deleted, seed data deterministic. Applied to DQ-2.

3. **Finding v3.2-3 — Tenant relationship failure behavior**: Added fail-safe for when `current_user.tenant` cannot be resolved at all — reject with `403 Forbidden`. Applied to Section 8.10 and Section 8.11.

4. **Finding v3.2-4 — Repository verification**: Added Section 14 documenting comprehensive codebase verification. All 14 items verified against actual repository with file paths. No discrepancies found.

5. **Finding v3.2-5 — Tenant-scoped aggregate queries**: All progress summary (Section 8.1) and admin mentor statistics (Section 8.12) aggregate queries now include explicit `tenant_id` filtering. Provides defense-in-depth beyond implicit scoping from role checks. Applied to Section 8.1 and Section 8.12.

### Changes from v3.0 to v3.1 (7 third-round corrections)

1. **Finding v3.1-1 — Trainee support-ticket reopening**: Added `PUT /api/v1/support-requests/{request_id}/status` for trainees to reopen own resolved tickets. Added endpoint to DQ-1, Section 2, Section 3 permission matrix, new Section 8.9 contract, Section 9 file plan (3 endpoints), Section 12 test plan. Total endpoints: 11 → 12.
2. **Finding v3.1-2 — NULL organization_id handling**: Added defensive behavior when `organization_id` is NULL — return only own tenant, never `WHERE org_id IS NULL`. Applied to DQ-3 tenant boundary, Section 8.10, Section 8.11.
3. **Finding v3.1-3 — Tenant-scoped role checks**: All `require_*` dependency factories now verify `role.tenant_id == current_user.tenant_id`. Prevents cross-tenant role exploitation via the `user_role` M2M table. Applied to DQ-3, Section 3 auth code, Section 11 security.
4. **Finding v3.1-4 — Pagination validation**: Added `skip >= 0` validation, `1 <= limit <= 100` with 422 for < 1 and silent cap for > 100. Added stable secondary sort by record `id ASC` to all collection endpoints. Applied to Section 8.0.
5. **Finding v3.1-5 — Feedback update validation**: Added `@model_validator` to `MentorFeedbackUpdate` to reject empty payloads. Defined explicit NULL handling — `None` values skipped during update (not written to NOT NULL columns). Applied to Section 7.1 schema, Section 8.4 contract.
6. **Finding v3.1-6 — Mentor deactivation behavior**: Specified support request behavior when MentorTrainee becomes inactive. Deactivated mentor loses access; tickets remain accessible to other active mentors; trainee always retains self-view. Applied to Section 5 deactivation, Section 8.5.
7. **Finding v3.1-7 — Support lifecycle diagram correction**: Made DQ-1 state machine diagram consistent with Section 4. Added role annotations and endpoint references to transition table. Only mentors can `resolved → closed`; trainees can only `resolved → open` on own tickets; `closed` is terminal. Applied to DQ-1 diagram and rules, Section 4 state machine table.

### Changes from v2.0 to v3.0 (8 review findings resolved)

1. **Finding 1 — Admin permissions mismatch**: Removed admin R access for feedback, support requests, and support tickets from role-permission matrix. No admin endpoints for those resources in Phase 10D scope. (DQ-3, Section 13)
2. **Finding 2 — Trainee feedback access**: Explicitly deferred `GET /api/v1/feedback/me`. Removed trainee feedback viewing from DQ-4 authorization. Added to exclusions list. (DQ-4, Section 13)
3. **Finding 3 — Idempotent mentor assignment seeding**: Added detailed find-reactivate-create pattern with tenant/role validation pseudocode. (DQ-2)
4. **Finding 4 — Nullable mentor_name**: Changed `MentorFeedbackResponse.mentor_name` from `str` to `Optional[str] = None`. Documented service layer handling of NULL mentor joins. (DQ-4, Section 7.1, Section 8.2)
5. **Finding 5 — Backend status transition enforcement**: Added explicit `ALLOWED_TRANSITIONS` map, 5-step validation sequence, `resolved_at` clearing on reopen, and rejection response codes. (Section 4)
6. **Finding 6 — Admin mentors router file**: Added `backend/app/api/v1/endpoints/admin_mentors.py` to file plan. Updated file count from 16 to 17 new files. (DQ-6, Section 2, Section 9)
7. **Finding 7 — ORM model reconciliation**: Corrected all timestamps to `DateTime` + `default=datetime.utcnow` (not `DateTime(timezone=True)` / `server_default=func.now()`). Changed `updated_at` to NOT NULL with default. Removed 8 redundant single-column indexes. Fixed TenantResponse `subdomain` -> `slug`. Fixed progress computation (`is_submitted = False`, not `status = "pending"`; score is Integer). Fixed audit log `resource_id` as `str()`. Removed non-existent `settings` field from TenantResponse. Migration SQL corrected to `TIMESTAMP`. (DQ-5, Section 6, Section 7, Section 8)
8. **Finding 8 — Pagination specification**: Added `skip`/`limit` params to all 6 collection endpoints. Defined `max_limit = 100`. Specified default sorting per endpoint. Added Section 8.0 pagination table. (Section 8)

### Additional requirements addressed

- **Transactional audit logging**: Documented in Section 11 — audit writes within same DB transaction as data mutations.
- **Private feedback protection**: Documented in DQ-4 and Section 11 — private feedback never exposed to trainees.
- **JWT-derived identity**: Already documented in Section 11 — all endpoints use `get_current_user()`.
- **Migration revision chain**: Verified: `005` -> `004` -> `003` -> `002` -> `001`.
- **Seed script idempotency**: Documented find-reactivate-create pattern in DQ-2.
- **Negative tests**: Added to Section 12 — cross-tenant, unauthorized roles, unrelated mentors, private feedback, invalid transitions.

### Final Counts (v3.3)

| Metric | v3.2 | v3.3 | Change |
|--------|------|------|--------|
| Endpoints | 12 | 12 | No change |
| New files | 17 | 17 | No change |
| Modified files | 5 | 6 | +1 (auth/dependencies.py) |
| Total files | 22 | 23 | +1 |
| New database tables | 3 | 3 | No change |
| Existing tables modified | 0 | 0 | No change |
| Database indexes (new) | 9 + 1 unique constraint | 9 + 1 unique constraint | No change |
| Repository verification items | 14 verified | 18 verified | +4 (aggregate query models) |
