# DEF-012: Login Performance Profiling Report

**Date**: 2026-12-04  
**Status**: PROFILING COMPLETE (No implementation changes made)  
**Defect**: "Login response time exceeds 2 seconds"

---

## Executive Summary

This report documents the complete login flow analysis and identifies performance bottlenecks. Per Phase E instructions, **no implementation changes have been made**. This report provides findings for review before any optimization work begins.

---

## 1. Login Flow Architecture

### 1.1 Frontend Sequence (authStore.login)

```
User clicks "Sign In"
        │
        ▼
┌─────────────────────────────────────┐
│ 1. authStore.login(credentials)     │
│    └─ authService.login(creds)      │
│       ├─ POST /auth/login           │ ◀─ API Call #1
│       ├─ localStorage.set(tokens)   │
│       └─ GET /users/me              │ ◀─ API Call #2 (in authService)
│          └─ setAuthCookie(user)     │
│                                     │
│ 2. authService.getCurrentUser()     │ ◀─ API Call #3 (DUPLICATE!)
│    └─ setAuthCookie(user)           │    (called again in authStore)
│                                     │
│ 3. router.push(dashboard)           │
└─────────────────────────────────────┘
```

### 1.2 Backend Sequence (/auth/login)

```
POST /auth/login
        │
        ▼
┌─────────────────────────────────────┐
│ 1. UserService.authenticate_user()  │
│    ├─ get_by_email(email)           │ ◀─ DB Query #1
│    └─ verify_password()             │
│                                     │
│ 2. UserService.update_last_login()  │ ◀─ DB Query #2
│                                     │
│ 3. create_access_token()            │
│ 4. create_refresh_token()           │
│                                     │
│ 5. Return TokenResponse             │
└─────────────────────────────────────┘
```

### 1.3 Backend Sequence (GET /users/me)

```
GET /users/me (each call)
        │
        ▼
┌─────────────────────────────────────┐
│ 1. get_current_user (dependency)    │
│    ├─ verify_token(jwt)             │
│    └─ UserRepository.get_with_roles │ ◀─ DB Query #3 (per call)
│       └─ selectinload(roles)        │
│                                     │
│ 2. get_with_roles(user_id) AGAIN    │ ◀─ DB Query #4 (redundant)
│                                     │
│ 3. Return UserWithRolesResponse     │
└─────────────────────────────────────┘
```

---

## 2. Performance Bottlenecks Identified

### 2.1 CRITICAL: Duplicate /users/me API Calls

**Location**: Frontend  
**Files**:
- `frontend/src/services/authService.ts:32-38`
- `frontend/src/stores/authStore.ts:23-24`

**Issue**: The login flow makes TWO separate calls to GET /users/me:

1. **First call**: Inside `authService.login()` after storing tokens (line 34)
2. **Second call**: Inside `authStore.login()` via `authService.getCurrentUser()` (line 24)

**Impact**: 
- 2 unnecessary network round trips
- 2 redundant database queries for user+roles
- Estimated overhead: 200-400ms

**Code Evidence**:
```typescript
// authService.ts (lines 32-38) - CALL #1
try {
  const user = await api.get<User>("/users/me");
  setAuthCookie(user.data);
} catch {
  // Cookie will be set on next getCurrentUser call
}

// authStore.ts (lines 23-24) - CALL #2
await authService.login(credentials);
const user = await authService.getCurrentUser(); // DUPLICATE!
```

### 2.2 MODERATE: Redundant get_with_roles in /users/me Endpoint

**Location**: Backend  
**File**: `backend/app/api/v1/endpoints/users.py:35-45`

**Issue**: The `/users/me` endpoint calls `get_with_roles()` twice:
1. First via `get_current_user` dependency (line 36)
2. Second explicitly in the endpoint handler (line 41)

**Impact**: 2 database queries per /users/me call instead of 1

**Code Evidence**:
```python
@router.get("/me", response_model=UserWithRolesResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),  # Already has roles!
    session: AsyncSession = Depends(get_session),
) -> UserWithRolesResponse:
    repo = UserRepository(session)
    user_with_roles = await repo.get_with_roles(current_user.id)  # REDUNDANT!
```

### 2.3 MINOR: Cookie Setting Duplication

**Location**: Frontend  
**File**: `frontend/src/services/authService.ts`

**Issue**: `setAuthCookie()` is called twice during login:
1. In `authService.login()` after fetching user
2. In `authService.getCurrentUser()` (called by authStore)

**Impact**: Minimal (cookie operations are fast), but indicates architectural redundancy

### 2.4 INFO: No Eager Loading in authenticate_user

**Location**: Backend  
**File**: `backend/app/repositories/user.py:17-22`

**Issue**: `get_by_email()` doesn't eagerly load roles, so the subsequent `/users/me` call must fetch roles separately.

**Note**: This is not necessarily a problem if login doesn't need roles, but it means roles are fetched twice overall during the login flow.

---

## 3. Total Database Queries Per Login

| Step | Query | Description |
|------|-------|-------------|
| 1 | `get_by_email` | Authenticate user |
| 2 | `update` | Update last_login timestamp |
| 3 | `get_with_roles` | First /users/me (authService) |
| 4 | `get_with_roles` | Second /users/me (authStore) - DUPLICATE |
| 5 | `get_with_roles` | Inside /users/me endpoint - REDUNDANT |

**Total**: 5 database queries (could be reduced to 2-3)

---

## 4. Total API Calls Per Login

| Call | Endpoint | Purpose |
|------|----------|---------|
| 1 | POST /auth/login | Authenticate, get tokens |
| 2 | GET /users/me | Fetch user for cookie (authService) |
| 3 | GET /users/me | Fetch user for store (authStore) - DUPLICATE |

**Total**: 3 API calls (could be reduced to 1-2)

---

## 5. Recommended Optimizations (NOT IMPLEMENTED)

### Priority 1: Eliminate Duplicate /users/me Call
- Modify `authService.login()` to return the user object it fetches
- Update `authStore.login()` to use the returned user instead of calling `getCurrentUser()`
- **Estimated savings**: 200-400ms, 1 API call, 2 DB queries

### Priority 2: Fix Redundant get_with_roles in /users/me Endpoint
- The `current_user` from the dependency already has roles loaded
- Remove the second `get_with_roles()` call in the endpoint
- **Estimated savings**: 50-100ms per /users/me call

### Priority 3: Consider Combined Login+User Response
- Backend could return user data with roles in the login response
- Would reduce login to a single API call
- Requires API schema change and frontend update
- **Estimated savings**: 100-200ms

### Priority 4: Add Database Query Indices (if not present)
- Ensure `users.email` has an index
- Ensure foreign keys have indices
- Run EXPLAIN on login queries to verify index usage

---

## 6. Security Considerations

Any optimizations MUST maintain:
- JWT token integrity
- Tenant isolation in all queries
- Role-based access control
- Password hash verification (bcrypt timing)

**DO NOT**:
- Cache user data insecurely
- Skip role verification
- Weaken password hashing
- Trust client-supplied user data

---

## 7. Next Steps

1. **Review this report** with stakeholder
2. **Prioritize optimizations** based on effort vs. impact
3. **Create implementation plan** for approved changes
4. **Test performance** before and after each change
5. **Verify security** constraints are maintained

---

## Appendix: File References

| File | Purpose |
|------|---------|
| [authService.ts](frontend/src/services/authService.ts) | Frontend auth service |
| [authStore.ts](frontend/src/stores/authStore.ts) | Zustand auth store |
| [login/page.tsx](frontend/src/app/(auth)/login/page.tsx) | Login page component |
| [auth.py](backend/app/api/v1/endpoints/auth.py) | Backend auth endpoints |
| [users.py](backend/app/api/v1/endpoints/users.py) | Backend user endpoints |
| [dependencies.py](backend/app/auth/dependencies.py) | get_current_user dependency |
| [user.py (repo)](backend/app/repositories/user.py) | User repository |
| [user.py (service)](backend/app/services/user.py) | User service |

---

**Report generated**: 2026-12-04  
**Author**: Claude Code (Automated Analysis)  
**Status**: Ready for stakeholder review before implementation
