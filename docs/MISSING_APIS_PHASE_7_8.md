# Missing Backend APIs - Phase 7.8: Learning Experience Integration

This document identifies backend APIs that may need enhancement or creation to fully support the Phase 7.8 frontend implementation.

## Current Status

The Phase 7.8 frontend implementation uses existing backend APIs where available. The following sections identify gaps and recommendations.

---

## 1. User Enrollment Status API

### Current State
- `GET /courses/{tenant_id}` returns all courses
- No endpoint specifically returns user's enrolled courses with progress

### Needed Enhancement
```
GET /enrollments/user/{user_id}
Response: {
  enrollments: [
    {
      id: number,
      course_id: number,
      course: Course,
      progress_percentage: number,
      enrolled_at: string,
      completed_at: string | null,
      status: "active" | "completed" | "paused"
    }
  ]
}
```

### Security Requirements
- Backend must validate that the requesting user can only access their own enrollments
- Must enforce tenant isolation

---

## 2. User Assignment Submissions API

### Current State
- `POST /assignments/{id}/submit` exists
- `GET /assignments/{tenant_id}` returns all assignments

### Needed Enhancement
```
GET /assignments/{assignment_id}/submissions/user/{user_id}
Response: {
  submission: {
    id: number,
    assignment_id: number,
    user_id: number,
    submission_text: string,
    submitted_at: string,
    is_graded: boolean,
    score: number | null,
    max_score: number,
    feedback: string | null,
    graded_by: number | null,
    graded_at: string | null
  } | null
}
```

### Security Requirements
- Backend must enforce assignment ownership (users can only view their own submissions)
- Trainers/admins can view submissions for grading

---

## 3. User Assessment Results API

### Current State
- `POST /assessments/{id}/submit` exists
- No endpoint to retrieve past assessment attempts

### Needed Enhancement
```
GET /assessments/{assessment_id}/results/user/{user_id}
Response: {
  results: [
    {
      id: number,
      assessment_id: number,
      user_id: number,
      score: number,
      total_points: number,
      passed: boolean,
      attempt_number: number,
      submitted_at: string,
      answers: Record<number, string> (optional, depending on policy)
    }
  ]
}
```

### Security Requirements
- Backend must enforce assessment permissions
- Do not expose correct answers before submission
- Do not expose other users' results

---

## 4. Learning Path Enrollment API

### Current State
- `GET /learning-paths/{tenant_id}` returns all learning paths
- No enrollment tracking for learning paths

### Needed Enhancement
```
POST /learning-paths/{id}/enroll
Request: { user_id: number }
Response: { enrollment_id: number, enrolled_at: string }

GET /learning-paths/user/{user_id}/enrolled
Response: {
  paths: [
    {
      learning_path: LearningPath,
      enrolled_at: string,
      progress_percentage: number,
      completed_courses: number[],
      current_course_id: number | null
    }
  ]
}
```

### Security Requirements
- Backend must validate enrollment and resource access
- Must enforce tenant isolation

---

## 5. Course Progress Tracking API

### Current State
- No explicit progress tracking endpoints

### Needed Enhancement
```
POST /courses/{course_id}/progress
Request: {
  user_id: number,
  lesson_id: number,
  completed: boolean,
  time_spent_minutes: number
}
Response: { 
  progress_percentage: number,
  completed_lessons: number[],
  total_lessons: number
}

GET /courses/{course_id}/progress/{user_id}
Response: {
  progress_percentage: number,
  completed_lessons: number[],
  total_lessons: number,
  last_accessed_lesson_id: number | null,
  time_spent_total_minutes: number
}
```

### Security Requirements
- Backend must validate user can only update their own progress
- Must enforce tenant isolation

---

## 6. Document Access API Enhancement

### Current State
- Document endpoints exist but may expose direct S3 URLs

### Recommendation
```
GET /documents/{document_id}/access
Response: {
  url: string (time-limited signed URL),
  expires_at: string,
  content_type: string
}
```

### Security Requirements
- Use authorized URLs returned by the backend
- Do not expose private S3 objects or construct public links to confidential files
- URLs should be time-limited and scoped to the requesting user

---

## 7. Recommendations/Personalized Content API

### Current State
- No personalization or recommendation engine

### Recommendation
If implementing recommendations:
```
GET /recommendations/courses/{user_id}
Response: {
  recommended: Course[],
  reasoning: string[] (optional)
}
```

### Security Requirements
- Do not label arbitrary courses as personalized recommendations without actual recommendation logic
- Backend should compute recommendations based on user progress, interests, role

---

## Implementation Priority

| API | Priority | Effort | Impact |
|-----|----------|--------|--------|
| User Enrollment Status | High | Medium | Critical for My Learning page |
| User Assignment Submissions | High | Low | Critical for assignment detail page |
| User Assessment Results | High | Medium | Required for showing past attempts |
| Course Progress Tracking | High | Medium | Required for progress display |
| Learning Path Enrollment | Medium | Medium | Enhances learning path experience |
| Document Access Enhancement | Medium | Low | Security improvement |
| Recommendations API | Low | High | Nice-to-have feature |

---

## Temporary Frontend Workarounds

The current frontend implementation includes the following workarounds:

1. **Enrollment Status**: The My Learning page attempts to call `getEnrolledCourses()` which may fall back to showing all published courses if the endpoint doesn't exist.

2. **Assignment Submissions**: The assignment detail page tracks local submission state but cannot persist or retrieve previous submissions without the backend endpoint.

3. **Assessment Results**: After submitting a quiz, results are shown from the response but cannot be retrieved on page reload.

4. **Progress Tracking**: Progress is not persisted between sessions without the backend endpoints.

These workarounds ensure the UI is functional for demonstration but require the listed APIs to be fully operational.

---

## Notes

- All APIs must enforce tenant isolation
- All APIs must validate user permissions before returning data
- Never rely only on frontend route guards for security
- Use backend evaluation results for grades (do not calculate authoritative grades in frontend)

---

## Security Findings (Phase 7.8 Final Validation)

### CRITICAL: Assessment Endpoints User ID Spoofing

**Location**: `backend/app/api/v1/endpoints/assessments.py`

**Issue**: The assessment endpoints accept `user_id` from query parameters or request body instead of deriving it from the authenticated token. This allows users to:
- Start assessments on behalf of other users (line 68)
- Submit assessments as other users (line 83-94)
- View other users' results (line 111)

**Affected Endpoints**:
```
POST /assessments/{id}/start    - user_id from Query param
POST /assessments/{id}/submit   - user_id from request body
GET  /assessments/{id}/results  - user_id from Query param
```

**Recommendation**: Refactor to use `get_current_user` dependency (like the assignment `submit_assignment` endpoint at line 166-191 of `assignments.py`) and derive `user_id` from the validated token.

**Example Fix**:
```python
@router.post("/assessments/{assessment_id}/submit")
async def submit_assessment(
    assessment_id: int,
    request: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),  # ADD THIS
    session: AsyncSession = Depends(get_session),
):
    user_id = current_user.id  # Derive from token, not request
    # ...
```

### Good Practice: Assignment Submission is Secure

**Location**: `backend/app/api/v1/endpoints/assignments.py:166-191`

The `submit_assignment` endpoint correctly:
- Uses `get_current_user` dependency
- Derives `user_id = current_user.id` from the token
- Validates tenant isolation (`assignment.tenant_id != tenant_id`)
