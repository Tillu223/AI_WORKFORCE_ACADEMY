# Role-Based Defect Report

**QA Engineer**: Senior QA Architect  
**Date**: 2026-12-04  
**Testing Phase**: Sequential Role-Based QA (Admin → Mentor → Trainee)

---

## Defect Summary

| ID | Severity | Type | Status | Affected Route |
|----|----------|------|--------|----------------|
| DEF-009 | HIGH | Security | Open | All protected routes |
| DEF-010 | HIGH | Performance | Open | /admin/courses |
| DEF-011 | MEDIUM | Data Integrity | Open | /trainee/courses |
| DEF-012 | HIGH | Performance | Open | /login |

---

## DEF-009: Protected Routes Accessible Without Authorization

**Severity**: HIGH  
**Type**: Security  
**Status**: Open - Awaiting Approval  
**Discovered**: 2026-12-04

### Description
Protected routes are accessible to unauthorized users. Client-side `ProtectedRoute` component can be bypassed by directly navigating to URLs.

### Reproduction Steps
1. Login as qa.trainee@qatesting.com
2. Navigate directly to /admin in browser address bar
3. **Result**: Admin dashboard loads successfully
4. **Expected**: Redirect to /trainee or /unauthorized

### Affected Routes
| Route | Trainee Access | Mentor Access | Expected |
|-------|----------------|---------------|----------|
| /admin | ALLOWED | ALLOWED | Blocked for both |
| /mentor | ALLOWED | n/a | Blocked for trainee |
| /dashboard | ALLOWED | ALLOWED | Should respect role |

### Root Cause
```
Location: frontend/src/components/auth/ProtectedRoute.tsx

The ProtectedRoute component only performs client-side checks using
React state. No server-side middleware validates JWT tokens or role
permissions before rendering protected pages.
```

### Recommended Fix
Implement Next.js middleware for server-side route protection:

```typescript
// middleware.ts
export function middleware(request: NextRequest) {
  const token = request.cookies.get('token') || 
                request.headers.get('Authorization');
  
  if (!token && isProtectedRoute(request.pathname)) {
    return NextResponse.redirect(new URL('/login', request.url));
  }
  
  // Validate role against route pattern
  const userRole = decodeToken(token)?.role;
  if (!hasRouteAccess(userRole, request.pathname)) {
    return NextResponse.redirect(new URL(`/${userRole}`, request.url));
  }
}
```

### Impact
- **Security Risk**: Unauthorized data access
- **Compliance**: May violate data protection requirements
- **User Trust**: Users may access data they shouldn't see

---

## DEF-010: N+1 API Query Pattern on Admin Courses Page

**Severity**: HIGH  
**Type**: Performance  
**Status**: Open - Awaiting Approval  
**Discovered**: 2026-12-04

### Description
Admin courses page makes 21 sequential API calls to load course data, resulting in 13.3 second load time.

### Reproduction Steps
1. Login as qa.admin@qatesting.com
2. Navigate to /admin/courses
3. Open browser DevTools → Network tab
4. **Result**: 21 API calls observed (1 to /learning-paths, 20 to /courses)
5. **Expected**: 1-2 API calls maximum

### Metrics
| Metric | Value | Target |
|--------|-------|--------|
| API Calls | 21 | 1-2 |
| Load Time | 13,300ms | <2,000ms |
| User Perception | Very Slow | Fast |

### Root Cause
```
Location: frontend/src/services/adminService.ts:149-184

Backend /courses endpoint requires learning_path_id parameter,
forcing frontend to:
1. Fetch all learning paths (1 call)
2. Fetch courses for each path (N calls)

If tenant has 20 learning paths → 1 + 20 = 21 API calls
```

### Recommended Fix
**Backend Enhancement** (Preferred):

```python
# backend/app/api/v1/endpoints/learning.py
@router.get("/courses", response_model=list[CourseResponse])
async def list_courses(
    learning_path_id: Optional[int] = Query(None),
    tenant_id: Optional[int] = Query(None),  # ADD THIS
    ...
):
    if tenant_id:
        # Return all courses for tenant's learning paths in one query
        return await service.list_courses_by_tenant(tenant_id)
    elif learning_path_id:
        return await service.list_courses(learning_path_id)
    else:
        raise HTTPException(400, "learning_path_id or tenant_id required")
```

### Impact
- **UX**: Users perceive application as slow
- **Server Load**: 21x more API requests than necessary
- **Scalability**: Problem worsens as learning paths increase

---

## DEF-011: Trainee Courses Page Incorrect API Call

**Severity**: MEDIUM  
**Type**: Data Integrity  
**Status**: Open - Awaiting Approval  
**Discovered**: 2026-12-04

### Description
Trainee courses page passes `tenant_id` to a function expecting `learningPathId`, causing incorrect or no data to load.

### Reproduction Steps
1. Login as qa.trainee@qatesting.com
2. Navigate to /trainee/courses
3. Check network calls in DevTools
4. **Result**: API called with tenant_id as learning_path_id
5. **Expected**: API called with actual learning path IDs

### Code Evidence
```typescript
// frontend/src/app/(dashboard)/trainee/courses/page.tsx:39
const data = await learningService.getCourses(user.tenant_id);  // WRONG

// frontend/src/services/learningService.ts:55
async getCourses(learningPathId: number): Promise<Course[]> {
  const response = await api.get<Course[]>("/courses", {
    params: { learning_path_id: learningPathId },  // Sends tenant_id here!
  });
```

### Potential Impact
- Shows courses from wrong learning path (if tenant_id matches a path ID)
- Shows empty results (if no path with that ID)
- Shows 404/403 errors
- Data inconsistency for trainee users

### Recommended Fix
```typescript
// Add to learningService.ts
async getAllCourses(tenantId: number): Promise<Course[]> {
  const paths = await this.getLearningPaths(tenantId);
  const coursePromises = paths.map(path => this.getCourses(path.id));
  const courseArrays = await Promise.all(coursePromises);
  return courseArrays.flat();
}

// Update trainee/courses/page.tsx
const data = await learningService.getAllCourses(user.tenant_id);
```

---

## DEF-012: Slow Login Performance

**Severity**: HIGH  
**Type**: Performance  
**Status**: Open - Requires Investigation  
**Discovered**: 2026-12-04

### Description
Login takes 9.7-10.8 seconds across all user roles, significantly exceeding the <3 second target.

### Measurements
| Role | Login Duration | Target |
|------|----------------|--------|
| Admin | 10,866ms | <3,000ms |
| Mentor | 10,219ms | <3,000ms |
| Trainee | 9,712ms | <3,000ms |

### Suspected Causes
1. **Backend Auth**: Database queries during token generation
2. **User Hydration**: Full user object with roles/permissions fetched
3. **Frontend State**: Zustand store initialization
4. **Post-Login**: Initial dashboard data prefetch

### Recommended Investigation
1. Profile backend `/auth/token` endpoint
2. Add timing logs to identify slowest operations
3. Consider Redis token caching
4. Defer non-critical state hydration

### Files to Investigate
- `backend/app/api/v1/endpoints/auth.py`
- `frontend/src/services/authService.ts`
- `frontend/src/stores/authStore.ts`

---

## Approval Status

All defect fixes require explicit user approval before implementation:

| Defect | Fix Complexity | Ready | Approved |
|--------|---------------|-------|----------|
| DEF-009 | High (middleware) | Yes | Pending |
| DEF-010 | Medium (backend API) | Yes | Pending |
| DEF-011 | Low (frontend fix) | Yes | Pending |
| DEF-012 | Medium (investigation) | Yes | Pending |

---

## Related Reports

- [SLOW_LOADING_PERFORMANCE_REPORT.md](./SLOW_LOADING_PERFORMANCE_REPORT.md)
- [ROLE_BASED_QA_TEST_REPORT.md](./ROLE_BASED_QA_TEST_REPORT.md)
- [PLAYWRIGHT_DEFECT_REPORT.md](./PLAYWRIGHT_DEFECT_REPORT.md)

---

**Report Generated**: 2026-12-04  
**Next Action**: Await user approval for fixes
