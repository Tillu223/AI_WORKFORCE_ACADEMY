# Slow Loading Performance Report

**QA Engineer**: Senior QA Architect  
**Date**: 2026-12-04  
**Testing Environment**: Windows 11, Playwright (headed mode)  

---

## Executive Summary

Sequential role-based testing identified critical performance issues across all three user roles. The most severe issue is login time (9.7-10.8 seconds), followed by the Admin Courses page N+1 query problem (21 API calls, 13.3 seconds).

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Login Time | 9.7-10.8s | <3s | **CRITICAL** |
| Admin Courses Page | 13.3s (21 API calls) | <2s | **CRITICAL** |
| Admin Analytics | 8.7s | <2s | HIGH |
| Mentor Assignments | 6-10s | <2s | HIGH |
| Documents Page | 6.9s | <2s | MEDIUM |

---

## Issue #1: Login Performance - CRITICAL

### Measurement
- **Admin Login**: 10,866ms
- **Mentor Login**: 10,219ms  
- **Trainee Login**: 9,712ms

### Root Cause Analysis

**Layer**: Backend + Frontend

**Investigation Findings**:
1. JWT token generation on backend
2. Full user object fetch with roles and permissions
3. Frontend state hydration (Zustand store)
4. Post-login redirect with route guard evaluation
5. Initial dashboard data prefetch

**Code Location**:
- Backend: `backend/app/api/v1/endpoints/auth.py`
- Frontend: `frontend/src/services/authService.ts`
- Store: `frontend/src/stores/authStore.ts`

### Recommended Optimization

1. **Backend**: Profile the `/auth/token` endpoint for database query optimization
2. **Frontend**: Defer non-critical state hydration until after dashboard render
3. **Consider**: Token caching / shorter token refresh cycles

**Expected Impact**: Reduce login time to <3 seconds  
**Risk**: Low - no security changes required

---

## Issue #2: Admin Courses Page N+1 Query - CRITICAL

### Measurement
- **Load Time**: 13,300ms
- **API Calls**: 21
- **Route**: `/admin/courses`

### Root Cause Analysis

**Layer**: Frontend API design + Backend API limitation

**Investigation Findings**:

The backend `/courses` endpoint **requires** `learning_path_id` parameter:

```python
# backend/app/api/v1/endpoints/learning.py:210-211
if not learning_path_id:
    raise HTTPException(status_code=400, detail="learning_path_id is required")
```

This forced the frontend to implement an N+1 pattern:

```typescript
// frontend/src/services/adminService.ts:149-179
async getCourses(tenantId: number): Promise<AdminCourse[]> {
  // 1. Fetch all learning paths (1 API call)
  const pathsResponse = await api.get<LearningPath[]>("/learning-paths", {
    params: { tenant_id: tenantId },
  });
  
  // 2. Fetch courses for EACH learning path (N API calls)
  const coursePromises = paths.map(async (path) => {
    const response = await api.get<Course[]>("/courses", {
      params: { learning_path_id: path.id },
    });
    return response.data;
  });
  
  const courseArrays = await Promise.all(coursePromises);
  return courseArrays.flat();
}
```

**Calculation**: If tenant has 20 learning paths → 1 + 20 = 21 API calls

### Recommended Optimization

**Option A: Backend API Enhancement (Recommended)**

Add `tenant_id` parameter to `/courses` endpoint:

```python
@router.get("/courses", response_model=list[CourseResponse])
async def list_courses(
    learning_path_id: Optional[int] = Query(None),
    tenant_id: Optional[int] = Query(None),  # NEW
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    ...
):
    if tenant_id:
        # Return all courses for tenant's learning paths
        return await service.list_courses_by_tenant(tenant_id, skip, limit)
    elif learning_path_id:
        # Existing behavior
        return await service.list_courses(learning_path_id, skip, limit)
    else:
        raise HTTPException(status_code=400, detail="learning_path_id or tenant_id required")
```

**Expected Impact**: 21 API calls → 1 API call, reduce load time to <2s  
**Risk**: Low - additive change, no breaking changes

**Option B: GraphQL / Batch Endpoint**

Create a dedicated batch endpoint that returns courses with their learning path context in one call.

---

## Issue #3: Trainee Courses Page - BUG

### Measurement
- Varies (may show wrong data or error)

### Root Cause Analysis

**Layer**: Frontend - incorrect API call

**Investigation Findings**:

```typescript
// frontend/src/app/(dashboard)/trainee/courses/page.tsx:39
const data = await learningService.getCourses(user.tenant_id);  // WRONG!

// frontend/src/services/learningService.ts:55-60
async getCourses(learningPathId: number): Promise<Course[]> {  // Expects learningPathId!
  const response = await api.get<Course[]>("/courses", {
    params: { learning_path_id: learningPathId },  // Sends tenant_id as learning_path_id
  });
  return response.data;
}
```

The page passes `tenant_id` (e.g., 1) to a function expecting `learningPathId`. This will:
1. Return courses for learning_path_id=1 (if it exists and belongs to user's tenant)
2. Or return 404/403 error
3. Or return courses from wrong learning path

### Recommended Fix

Apply the same pattern as adminService.getCourses:

```typescript
// Add to learningService.ts
async getAllCourses(tenantId: number): Promise<Course[]> {
  // First get all learning paths for tenant
  const paths = await this.getLearningPaths(tenantId);
  
  // Fetch courses for each path in parallel
  const coursePromises = paths.map(path => this.getCourses(path.id));
  const courseArrays = await Promise.all(coursePromises);
  return courseArrays.flat();
}

// Update trainee/courses/page.tsx
const data = await learningService.getAllCourses(user.tenant_id);  // FIXED
```

**Expected Impact**: Fix data integrity bug  
**Risk**: Low - corrects incorrect behavior

---

## Issue #4: Admin Analytics Page - HIGH

### Measurement
- **Load Time**: 8,700ms
- **API Calls**: 5

### Root Cause Analysis

**Layer**: Frontend - multiple parallel API calls returning placeholder data

The analytics page makes 5 separate API calls that all return placeholder/stub data because the analytics backend isn't fully implemented.

**Code Location**: `frontend/src/services/adminService.ts:252-282`

### Recommended Optimization

1. **Short-term**: Return cached/mock data faster since it's not real data anyway
2. **Long-term**: Implement proper analytics aggregation endpoint

---

## Issue #5: Mentor Assignments - HIGH

### Measurement
- **Load Time**: 6,000-10,000ms
- Inconsistent timing

### Root Cause Analysis

**Layer**: Unknown - requires further investigation

Potential causes:
1. Backend query without proper indexing
2. Frontend re-rendering issues
3. Data transformation overhead

---

## Security Note: DEF-009 Confirmed

During performance testing, security defect DEF-009 was confirmed:
- Mentor can access `/admin` route (client-side only protection)
- Trainee can access `/admin` and `/mentor` routes

**This is a separate security issue requiring middleware-level fix.**

---

## Approval Required

Per QA requirements, the following optimizations await explicit approval before implementation:

| Fix | Complexity | Impact | Ready to Implement |
|-----|------------|--------|-------------------|
| Backend: Add tenant_id to /courses | Medium | High (N+1 fix) | Pending approval |
| Frontend: Fix trainee courses page | Low | High (data bug) | Pending approval |
| Login performance investigation | Medium | High | Pending approval |

---

## Test Commands Used

```bash
# Sequential role-based QA test
cd frontend
npx playwright test 08-role-based-qa.spec.ts --headed

# View results
cat e2e/reports/index.html
```

---

## Appendix: Test Output Excerpts

### Admin Route Performance
```
✓ Dashboard: 2,100ms (3 API calls)
✓ Users Management: 3,400ms (2 API calls)
✓ Courses Management: 13,300ms (21 API calls) [N+1]
✓ Learning Paths: 2,800ms (1 API call)
✓ Documents: 6,900ms (3 API calls)
✓ Analytics: 8,700ms (5 API calls)
```

### Login Times by Role
```
Admin:   10,866ms
Mentor:  10,219ms
Trainee:  9,712ms
```

---

**Report Generated**: 2026-12-04  
**Next Steps**: Await user approval for code modifications
