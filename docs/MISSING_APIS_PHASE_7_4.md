# Missing APIs for Mentor Dashboard (Phase 7.4)

This document outlines the backend APIs required for full mentor dashboard functionality that are not currently implemented.

## Critical: Missing Database Model

**The `mentor_trainee` relationship table does not exist in the database.** This is the foundational model needed for mentor functionality. Without it, mentors cannot be assigned to trainees.

### Suggested Model

```python
mentor_trainee = Table(
    "mentor_trainee",
    Base.metadata,
    Column("mentor_id", ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    Column("trainee_id", ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    Column("tenant_id", ForeignKey("tenant.id", ondelete="CASCADE")),
    Column("assigned_at", DateTime, default=datetime.utcnow),
    Column("is_active", Boolean, default=True),
)
```

---

## 1. Get Mentor's Assigned Trainees API

### Endpoint Required
```
GET /api/v1/mentors/me/trainees
```

### Why It Is Necessary
The mentor dashboard needs to display the list of trainees assigned to the current mentor. This is the core functionality of the mentor role.

### Suggested Request Schema
```
GET /api/v1/mentors/me/trainees
Query Parameters:
  - tenant_id: int (required)
  - skip: int (optional, default: 0)
  - limit: int (optional, default: 100)
  - is_active: bool (optional) - filter active assignments only
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "user_id": 5,
    "full_name": "John Smith",
    "email": "john.smith@company.com",
    "department": "Engineering",
    "avatar_url": "https://...",
    "assigned_at": "2026-11-01T10:00:00Z",
    "is_active": true,
    "progress_summary": {
      "enrolled_paths": 2,
      "completed_courses": 5,
      "pending_assignments": 3,
      "average_score": 82.5
    }
  }
]
```

---

## 2. Get Trainee Progress Details API

### Endpoint Required
```
GET /api/v1/mentors/trainees/{trainee_id}/progress
```

### Why It Is Necessary
Mentors need to view detailed progress information for each of their assigned trainees, including course completion, quiz scores, and activity.

### Suggested Request Schema
```
GET /api/v1/mentors/trainees/{trainee_id}/progress
Query Parameters:
  - tenant_id: int (required)
```

### Suggested Response Schema
```json
{
  "trainee_id": 5,
  "full_name": "John Smith",
  "enrolled_paths": [
    {
      "id": 1,
      "title": "Python Fundamentals",
      "progress_percentage": 65,
      "courses_completed": 3,
      "total_courses": 5,
      "last_accessed_at": "2026-12-02T15:30:00Z"
    }
  ],
  "recent_assessments": [
    {
      "id": 1,
      "title": "Python Basics Quiz",
      "score": 85,
      "passed": true,
      "completed_at": "2026-12-01T10:00:00Z"
    }
  ],
  "pending_assignments": 3,
  "total_learning_hours": 24.5,
  "last_active_at": "2026-12-02T16:00:00Z"
}
```

---

## 3. Get Mentor's Pending Assignment Reviews API

### Endpoint Required
```
GET /api/v1/mentors/me/assignments/pending-review
```

### Why It Is Necessary
Mentors need to see all assignments submitted by their assigned trainees that are awaiting review/grading.

### Suggested Request Schema
```
GET /api/v1/mentors/me/assignments/pending-review
Query Parameters:
  - tenant_id: int (required)
  - skip: int (optional, default: 0)
  - limit: int (optional, default: 100)
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "assignment_id": 10,
    "assignment_title": "Python Data Structures Exercise",
    "trainee_id": 5,
    "trainee_name": "John Smith",
    "submitted_at": "2026-12-02T14:00:00Z",
    "due_date": "2026-12-05T23:59:00Z",
    "max_score": 100,
    "submission_text": "...",
    "submission_file_url": null
  }
]
```

**Note**: The existing `GET /assignments/{id}/submissions` endpoint exists but requires assignment ID and doesn't filter by mentor's trainees.

---

## 4. Grade Assignment as Mentor API

### Endpoint Issue
The existing `POST /assignments/{id}/grade/{user_id}` endpoint requires `instructor` or `admin` role.

### Suggested Change
Either:
1. Add `mentor` role to the allowed roles for grading their own trainees' submissions
2. Create a separate endpoint: `POST /api/v1/mentors/assignments/{submission_id}/grade`

### Why It Is Necessary
Mentors should be able to grade assignments submitted by their assigned trainees without requiring instructor privileges.

---

## 5. Mentor Feedback API

### Endpoint Required
```
POST /api/v1/mentors/feedback
GET /api/v1/mentors/me/feedback
GET /api/v1/mentors/trainees/{trainee_id}/feedback
```

### Why It Is Necessary
Mentors need to provide and view feedback for their trainees outside of assignment grading. This includes general progress feedback, recommendations, and notes.

### Suggested Request Schema (POST)
```
POST /api/v1/mentors/feedback
Body:
{
  "trainee_id": 5,
  "feedback_type": "progress" | "recommendation" | "general",
  "content": "Great progress this week...",
  "is_private": false
}
Query Parameters:
  - tenant_id: int (required)
```

### Suggested Response Schema (GET)
```json
[
  {
    "id": 1,
    "mentor_id": 10,
    "mentor_name": "Dr. Jane Smith",
    "trainee_id": 5,
    "feedback_type": "progress",
    "content": "Great progress this week...",
    "is_private": false,
    "created_at": "2026-12-02T10:00:00Z"
  }
]
```

### Suggested Database Model
```python
class MentorFeedback(Base):
    __tablename__ = "mentor_feedback"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    mentor_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"))
    feedback_type: Mapped[str] = mapped_column(String(50))
    content: Mapped[str] = mapped_column(Text)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

---

## 6. Mentor Dashboard Statistics API

### Endpoint Required
```
GET /api/v1/mentors/me/stats
```

### Why It Is Necessary
The mentor dashboard needs aggregated statistics for the mentoring overview section.

### Suggested Response Schema
```json
{
  "total_trainees": 8,
  "active_trainees": 6,
  "pending_evaluations": 5,
  "assignments_to_review": 12,
  "feedback_given_this_month": 15,
  "average_trainee_progress": 72.5,
  "escalations_pending": 2
}
```

---

## 7. Support Requests / Escalations API

### Endpoint Required
```
GET /api/v1/mentors/me/support-requests
POST /api/v1/support-requests
```

### Why It Is Necessary
Trainees may need to escalate issues or request additional support from their mentor. This requires a support request system.

### Suggested Database Model
```python
class SupportRequest(Base):
    __tablename__ = "support_request"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    mentor_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"))
    subject: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String(20), default="normal")
    status: Mapped[str] = mapped_column(String(50), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "trainee_id": 5,
    "trainee_name": "John Smith",
    "subject": "Need help with Python project",
    "description": "...",
    "priority": "high",
    "status": "open",
    "created_at": "2026-12-02T09:00:00Z"
  }
]
```

---

## 8. Mentor Activity Feed API

### Endpoint Required
```
GET /api/v1/mentors/me/activity
```

### Why It Is Necessary
The dashboard shows recent mentoring activity including feedback given, assignments graded, and trainee interactions.

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "type": "assignment_graded",
    "title": "Graded Python Exercise",
    "description": "You graded John Smith's assignment (Score: 85/100)",
    "timestamp": "2026-12-02T14:30:00Z",
    "metadata": {
      "assignment_id": 10,
      "trainee_id": 5,
      "score": 85
    }
  },
  {
    "id": 2,
    "type": "feedback_given",
    "title": "Feedback to Sarah Johnson",
    "description": "You provided progress feedback",
    "timestamp": "2026-12-02T10:00:00Z",
    "metadata": {
      "feedback_id": 1,
      "trainee_id": 6
    }
  }
]
```

---

## Existing APIs That Can Be Leveraged

| API | Endpoint | Limitation |
|-----|----------|------------|
| List Users | `GET /users?tenant_id=X` | Returns all users, not filtered by mentor relationship |
| Get User | `GET /users/{id}` | Can get trainee details |
| List Assignments | `GET /assignments?tenant_id=X` | Returns all assignments, not filtered by mentor's trainees |
| Get Submissions | `GET /assignments/{id}/submissions?tenant_id=X` | Requires assignment ID, not mentor-aware |
| Grade Submission | `POST /assignments/{id}/grade/{user_id}` | Requires instructor/admin role |

---

## Implementation Priority

| Priority | API | Impact |
|----------|-----|--------|
| **Critical** | mentor_trainee model | Foundation for all mentor features |
| **High** | Get Mentor's Trainees | Core mentor functionality |
| **High** | Mentor Dashboard Stats | Overview section |
| **High** | Pending Assignment Reviews | Assignment review section |
| **Medium** | Grade as Mentor | Allow mentors to grade |
| **Medium** | Mentor Feedback | Feedback functionality |
| **Low** | Support Requests | Escalation system |
| **Low** | Mentor Activity Feed | Activity tracking |

---

## Current Workarounds

Until these APIs are implemented, the mentor dashboard will:

1. Show empty state for "My Trainees" section with explanation
2. Display placeholder statistics (zeros)
3. Show all assignments for the tenant (not filtered by mentor's trainees)
4. Disable grading functionality (requires instructor role)
5. Show empty feedback history with helpful prompts
6. Display empty support requests section
7. Show empty activity feed

## Security Considerations

All mentor endpoints must enforce:
- Tenant isolation (mentors can only see trainees from their tenant)
- Mentor-trainee relationship validation (mentors can only access their assigned trainees)
- Role-based access control (only users with mentor role can access mentor endpoints)
