# Missing Backend APIs - Phase 7.5 (Admin Dashboard)

This document lists backend API endpoints that are not yet implemented but are required for full Admin Dashboard functionality. The frontend gracefully handles missing endpoints by displaying empty states and console warnings.

## Priority: High

### User Management

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/users` | GET | List all users with filtering | Pending |
| `/api/v1/admin/users/{id}` | GET | Get user details | Pending |
| `/api/v1/admin/users` | POST | Create new user | Pending |
| `/api/v1/admin/users/{id}` | PUT | Update user | Pending |
| `/api/v1/admin/users/{id}` | DELETE | Delete/deactivate user | Pending |
| `/api/v1/admin/roles` | GET | List all roles | Pending |

### Platform Statistics

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/stats` | GET | Platform-wide statistics | Pending |

**Expected Response:**
```json
{
  "total_users": 0,
  "total_trainees": 0,
  "total_mentors": 0,
  "total_learning_paths": 0,
  "total_courses": 0,
  "total_assignments": 0,
  "completion_rate": 0.0
}
```

## Priority: Medium

### Tenant/Organization Management

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/tenants` | GET | List all tenants | Pending |
| `/api/v1/admin/tenants/{id}` | GET | Get tenant details | Pending |
| `/api/v1/admin/tenants/{id}/stats` | GET | Get tenant statistics | Pending |
| `/api/v1/admin/tenants` | POST | Create new tenant | Pending |
| `/api/v1/admin/tenants/{id}` | PUT | Update tenant | Pending |

### Learning Path Management (Admin View)

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/learning-paths` | GET | List all learning paths with admin metadata | Pending |
| `/api/v1/admin/learning-paths` | POST | Create learning path | Pending |
| `/api/v1/admin/learning-paths/{id}` | PUT | Update learning path | Pending |

### Course Management (Admin View)

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/courses` | GET | List all courses with admin metadata | Pending |
| `/api/v1/admin/courses` | POST | Create course | Pending |
| `/api/v1/admin/courses/{id}` | PUT | Update course | Pending |

### Mentor Management

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/mentors` | GET | List all mentors with workload data | Pending |
| `/api/v1/admin/mentors/{id}` | GET | Get mentor details with assigned trainees | Pending |

**Expected Response (GET /api/v1/admin/mentors):**
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "full_name": "string",
    "email": "string",
    "department": "string",
    "assigned_trainees": 0,
    "active_trainees": 0,
    "pending_reviews": 0,
    "last_active_at": "2026-12-03T00:00:00Z"
  }
]
```

## Priority: Low

### Document Management

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/documents` | GET | List all documents | Pending |
| `/api/v1/admin/documents/stats` | GET | Document processing statistics | Pending |
| `/api/v1/admin/documents` | POST | Upload document | Pending |
| `/api/v1/admin/documents/{id}` | DELETE | Delete document | Pending |
| `/api/v1/admin/documents/{id}/reprocess` | POST | Reprocess document | Pending |

**Expected Response (GET /api/v1/admin/documents/stats):**
```json
{
  "total_documents": 0,
  "processed_documents": 0,
  "pending_documents": 0,
  "failed_documents": 0,
  "total_chunks": 0
}
```

### Analytics

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/analytics` | GET | Comprehensive analytics overview | Pending |

**Expected Response:**
```json
{
  "learning_progress": {
    "total_enrollments": 0,
    "completed_paths": 0,
    "in_progress_paths": 0,
    "completion_rate": 0.0
  },
  "assessment_performance": {
    "total_assessments_taken": 0,
    "average_score": 0.0,
    "pass_rate": 0.0,
    "top_performing_courses": []
  },
  "user_engagement": {
    "daily_active_users": 0,
    "weekly_active_users": 0,
    "monthly_active_users": 0,
    "average_session_duration_minutes": 0,
    "total_chat_sessions": 0
  },
  "mentor_activity": {
    "active_mentors": 0,
    "total_feedback_given": 0,
    "assignments_reviewed": 0,
    "average_response_time_hours": 0.0
  }
}
```

### Admin Activity Log

| Endpoint | Method | Description | Current Status |
|----------|--------|-------------|----------------|
| `/api/v1/admin/activity` | GET | Recent admin activity log | Pending |

**Expected Response:**
```json
[
  {
    "id": "uuid",
    "admin_id": "uuid",
    "admin_name": "string",
    "action": "string",
    "target_type": "string",
    "target_id": "uuid",
    "details": "string",
    "created_at": "2026-12-03T00:00:00Z"
  }
]
```

## Implementation Notes

1. **Tenant Isolation**: All endpoints must respect tenant boundaries. Admin users should only see data for their tenant unless they have super-admin privileges.

2. **Role Authorization**: All `/api/v1/admin/*` endpoints require `admin` role or higher.

3. **Pagination**: List endpoints should support pagination with `skip` and `limit` query parameters.

4. **Filtering**: User and content list endpoints should support filtering by status, role, date ranges, etc.

5. **Service Layer Fallbacks**: The frontend service layer (`adminService.ts`) returns empty arrays/default objects when API calls fail, ensuring the UI remains functional.

## Related Files

- Frontend Service: `frontend/src/services/adminService.ts`
- Admin Types: `frontend/src/types/admin.ts`
- Admin Components: `frontend/src/components/admin/`
- Admin Pages: `frontend/src/app/(dashboard)/admin/`
