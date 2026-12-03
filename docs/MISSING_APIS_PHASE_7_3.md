# Missing APIs for Trainee Dashboard (Phase 7.3)

This document outlines the backend APIs that are required for full trainee dashboard functionality but are not currently implemented.

## 1. User Enrollments API

### Endpoint Required
```
GET /api/v1/users/{user_id}/enrollments
```

### Why It Is Necessary
The trainee dashboard needs to display the user's enrolled learning paths with progress information. Currently, we can list all learning paths, but we cannot determine which paths a specific user is enrolled in or their progress within each path.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/enrollments
Query Parameters:
  - tenant_id: int (required)
  - skip: int (optional, default: 0)
  - limit: int (optional, default: 100)
  - is_active: bool (optional) - filter active enrollments only
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "user_id": 1,
    "learning_path_id": 1,
    "learning_path": {
      "id": 1,
      "title": "Python Fundamentals",
      "description": "...",
      "difficulty_level": "beginner",
      "estimated_hours": 20,
      "is_published": true
    },
    "progress_percentage": 45.5,
    "courses_completed": 2,
    "total_courses": 5,
    "enrolled_at": "2026-11-01T10:00:00Z",
    "last_accessed_at": "2026-12-02T15:30:00Z",
    "is_active": true
  }
]
```

---

## 2. Dashboard Statistics API

### Endpoint Required
```
GET /api/v1/users/{user_id}/dashboard/stats
```

### Why It Is Necessary
The dashboard displays aggregated statistics (total enrolled paths, completed courses, average quiz score, upcoming deadlines, chat sessions, achievements). This requires a dedicated endpoint to compute these metrics server-side for performance and accuracy.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/dashboard/stats
Query Parameters:
  - tenant_id: int (required)
```

### Suggested Response Schema
```json
{
  "total_enrolled_paths": 3,
  "completed_courses": 7,
  "in_progress_courses": 2,
  "average_quiz_score": 85.5,
  "upcoming_deadlines": 4,
  "total_chat_sessions": 12,
  "achievements_earned": 5,
  "learning_streak_days": 7,
  "total_learning_hours": 45.5
}
```

---

## 3. User Activity Feed API

### Endpoint Required
```
GET /api/v1/users/{user_id}/activity
```

### Why It Is Necessary
The dashboard shows a "Recent Activity" section displaying the user's learning activities (completed lessons, passed quizzes, submitted assignments, started chat sessions). This requires an aggregated activity log.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/activity
Query Parameters:
  - tenant_id: int (required)
  - skip: int (optional, default: 0)
  - limit: int (optional, default: 20)
  - type: string (optional) - filter by activity type
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "type": "course_completed",
    "title": "Completed Python Basics",
    "description": "You completed the Python Basics course",
    "timestamp": "2026-12-02T14:30:00Z",
    "metadata": {
      "course_id": 1,
      "learning_path_id": 1,
      "score": 95
    }
  },
  {
    "id": 2,
    "type": "quiz_passed",
    "title": "Passed Data Types Quiz",
    "description": "Score: 90% - Great job!",
    "timestamp": "2026-12-02T10:15:00Z",
    "metadata": {
      "assessment_id": 5,
      "score": 90,
      "attempts": 1
    }
  }
]
```

### Activity Types
- `course_completed` - User completed a course
- `lesson_completed` - User completed a lesson
- `quiz_passed` - User passed an assessment
- `assignment_submitted` - User submitted an assignment
- `chat_started` - User started a chat session
- `achievement_earned` - User earned an achievement
- `path_enrolled` - User enrolled in a learning path

---

## 4. Mentor Assignment API

### Endpoint Required
```
GET /api/v1/users/{user_id}/mentor
```

### Why It Is Necessary
The dashboard displays mentor information for trainee support. Each trainee may be assigned a mentor for guidance. This requires an endpoint to retrieve the assigned mentor's information.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/mentor
Query Parameters:
  - tenant_id: int (required)
```

### Suggested Response Schema
```json
{
  "id": 10,
  "full_name": "Dr. Jane Smith",
  "email": "jane.smith@company.com",
  "department": "Learning & Development",
  "avatar_url": "https://...",
  "meeting_link": "https://calendly.com/jane-smith",
  "available_hours": "Mon-Fri 9AM-5PM EST",
  "specializations": ["Python", "Data Science", "Machine Learning"]
}
```

**Note**: Returns `null` or 404 if no mentor is assigned.

---

## 5. Personalized Recommendations API

### Endpoint Required
```
GET /api/v1/users/{user_id}/recommendations
```

### Why It Is Necessary
The dashboard shows "Recommended for You" learning paths. Currently, we display all published paths, but personalized recommendations based on user's learning history, interests, and skill gaps would provide better value.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/recommendations
Query Parameters:
  - tenant_id: int (required)
  - limit: int (optional, default: 5)
  - type: string (optional) - "learning_path" | "course" | "assessment"
```

### Suggested Response Schema
```json
[
  {
    "type": "learning_path",
    "id": 5,
    "title": "Advanced Machine Learning",
    "description": "...",
    "difficulty_level": "advanced",
    "estimated_hours": 40,
    "relevance_score": 0.95,
    "reason": "Based on your completion of Python for Data Science"
  }
]
```

---

## 6. Assessments by User API (Enhanced)

### Endpoint Required
```
GET /api/v1/users/{user_id}/assessments
```

### Why It Is Necessary
The current `/assessments` endpoint requires a `course_id`. The dashboard needs to show all available assessments for courses the user is enrolled in, along with their attempt history.

### Suggested Request Schema
```
GET /api/v1/users/{user_id}/assessments
Query Parameters:
  - tenant_id: int (required)
  - status: string (optional) - "not_started" | "in_progress" | "completed"
  - skip: int (optional)
  - limit: int (optional)
```

### Suggested Response Schema
```json
[
  {
    "id": 1,
    "course_id": 1,
    "course_title": "Python Basics",
    "title": "Python Fundamentals Quiz",
    "description": "...",
    "time_limit_minutes": 30,
    "passing_score": 70,
    "max_attempts": 3,
    "user_attempts": 1,
    "best_score": 85,
    "status": "completed",
    "is_published": true
  }
]
```

---

## Implementation Priority

| Priority | API | Impact |
|----------|-----|--------|
| High | User Enrollments | Core dashboard functionality |
| High | Dashboard Statistics | Stats overview section |
| Medium | User Activity Feed | Recent activity section |
| Medium | Assessments by User | Quizzes section accuracy |
| Low | Mentor Assignment | Mentor support section |
| Low | Personalized Recommendations | Enhanced UX |

## Current Workarounds

Until these APIs are implemented, the dashboard:
1. Shows empty enrolled paths (users can still browse and enroll)
2. Displays placeholder/zero statistics
3. Shows empty recent activity with helpful prompts
4. Shows "No mentor assigned" with explanation
5. Shows all published learning paths as recommendations (not personalized)
6. Cannot show user-specific assessment progress

## Notes

- All endpoints should respect tenant isolation
- Pagination should be supported for list endpoints
- Consider caching for dashboard stats (refresh every 5 minutes)
- Activity feed should be optimized for recent items (last 30 days)
