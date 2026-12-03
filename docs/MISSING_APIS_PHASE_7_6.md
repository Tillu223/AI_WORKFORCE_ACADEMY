# Missing APIs for Phase 7.6 - Profile & Settings

This document lists backend APIs that are required for full functionality of the Profile and Settings pages but are not currently implemented.

## Status: Pending Backend Implementation

### 1. Password Change Endpoint

**Required Endpoint:**
```
PUT /api/v1/users/me/password
```

**Request Schema:**
```json
{
  "current_password": "string",
  "new_password": "string"
}
```

**Response Schema:**
```json
{
  "message": "Password changed successfully"
}
```

**Security Requirements:**
- Must verify current password before accepting new password
- Must require authentication (Bearer token)
- Must enforce minimum password strength (8+ characters)
- Must not allow reuse of recent passwords
- Must invalidate all existing sessions after password change (optional but recommended)

**Current Status:** Not implemented. Frontend displays warning message and throws error when attempting to change password.

**Location in Frontend:** `frontend/src/services/userService.ts` - `changePassword()` method

---

### 2. Self-Update Profile Endpoint

**Required Endpoint:**
```
PUT /api/v1/users/me
```

**Current Implementation:** The existing `PUT /api/v1/users/{user_id}` endpoint is used, but this requires the client to know their own user ID and doesn't enforce that users can only update their own profile.

**Security Requirements:**
- Must verify that the authenticated user is updating their own profile
- Must not allow modification of sensitive fields (email, username, roles, tenant_id)
- Must validate all input fields

**Current Status:** Partially working via `PUT /api/v1/users/{user_id}`, but security should be enhanced to enforce self-update only.

**Location in Frontend:** `frontend/src/services/userService.ts` - `updateProfile()` method

---

### 3. Notification Preferences Endpoint

**Required Endpoints:**
```
GET /api/v1/users/me/preferences
PUT /api/v1/users/me/preferences
```

**Request/Response Schema:**
```json
{
  "email_notifications": true,
  "assignment_reminders": true,
  "course_updates": true,
  "mentor_messages": true
}
```

**Current Status:** Not implemented. Frontend uses local state only - preferences do not persist across sessions.

**Location in Frontend:** `frontend/src/app/(dashboard)/settings/page.tsx` - notification toggle handlers

---

### 4. Avatar Upload Endpoint

**Required Endpoint:**
```
POST /api/v1/users/me/avatar
```

**Request:** Multipart form data with image file

**Response Schema:**
```json
{
  "avatar_url": "string"
}
```

**Current Status:** Not implemented. UserUpdate schema includes `avatar_url` field but no upload mechanism exists.

**Location in Frontend:** Profile page could be enhanced to support avatar upload once backend is ready.

---

## Workarounds Implemented

1. **Password Change:** Frontend validates password input and displays appropriate error message indicating the feature is pending backend implementation.

2. **Profile Update:** Uses existing `PUT /api/v1/users/{user_id}` with the current user's ID. Backend should add authorization check to ensure users can only update their own profile.

3. **Notification Preferences:** Stored in component state only. Users see a warning that preferences are stored locally and won't persist.

---

## Priority Order for Backend Implementation

1. **High Priority:**
   - Password Change Endpoint (security-critical)
   - Self-Update Profile Endpoint with authorization

2. **Medium Priority:**
   - Notification Preferences Endpoint

3. **Low Priority:**
   - Avatar Upload Endpoint

---

## Notes for Backend Team

- All endpoints should require authentication via Bearer token
- All endpoints should enforce tenant isolation
- Password change should follow OWASP guidelines
- Consider rate limiting on password change endpoint to prevent brute force
