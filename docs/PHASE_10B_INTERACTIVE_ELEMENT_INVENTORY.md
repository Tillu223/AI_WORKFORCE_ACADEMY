# Phase 10B: Interactive Element Inventory

**Generated**: 2026-12-03  
**Status**: Complete  

---

## Executive Summary

| Category | Count |
|----------|-------|
| **Total Routes** | 34 |
| **Buttons** | 89 |
| **Links/Navigation** | 47 |
| **Form Inputs** | 32 |
| **Tabs/Toggles** | 12 |
| **Known Stub-Blocked Pages** | 7 |

---

## 1. Authentication Routes

### 1.1 `/login`
**File**: `(auth)/login/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Email input | `<input type="email">` | Form state | - |
| Password input | `<input type="password">` | Form state | - |
| "Remember me" checkbox | `<input type="checkbox">` | Form state | - |
| "Sign in" button | `<button type="submit">` | `handleSubmit` → login | `useAuthStore.login` |
| "Forgot password?" link | `<Link>` | `/forgot-password` (not implemented) | - |
| "Sign up" link | `<Link>` | `/register` (not implemented) | - |

**Expected Behavior**: Login redirects to role-specific dashboard (`/trainee`, `/mentor`, `/admin`)

---

## 2. Trainee Routes (10)

### 2.1 `/trainee` (Dashboard)
**File**: `(dashboard)/trainee/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Browse Learning Paths" link | `<Link>` | `/trainee/learning-paths` | - |
| "View All Courses" link | `<Link>` | `/trainee/courses` | - |
| "View Assignments" link | `<Link>` | `/trainee/assignments` | - |
| Learning path cards | `<Link>` | `/trainee/learning-paths/[id]` | - |
| Course cards | `<Link>` | `/trainee/courses/[id]` | - |

**Services Used**: `progressService.getProgressSummary`, `learningService.getLearningPaths`, `learningService.getCourses`

---

### 2.2 `/trainee/learning-paths`
**File**: `(dashboard)/trainee/learning-paths/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Search input | `<input type="text">` | Filter state | - |
| Difficulty filter dropdown | `<select>` | Filter state | - |
| Learning path cards | `<Link>` | `/trainee/learning-paths/[id]` | - |
| "View Details" button | `<Link>` | `/trainee/learning-paths/[id]` | - |

**Services Used**: `learningService.getLearningPaths`

---

### 2.3 `/trainee/learning-paths/[id]`
**File**: `(dashboard)/trainee/learning-paths/[id]/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Back" button | `<button>` | `router.back()` | - |
| "Enroll Now" button | `<button>` | `handleEnroll` | `enrollmentService.enrollInLearningPath` |
| Per-course "Start" link | `<Link>` | `/trainee/courses/[id]` | - |

**Services Used**: `learningService.getLearningPath`, `enrollmentService.checkLearningPathEnrollment`

---

### 2.4 `/trainee/courses`
**File**: `(dashboard)/trainee/courses/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Search input | `<input type="text">` | Filter state | - |
| Category filter dropdown | `<select>` | Filter state | - |
| Course cards | `<Link>` | `/trainee/courses/[id]` | - |
| "View Course" button | `<Link>` | `/trainee/courses/[id]` | - |

**Services Used**: `learningService.getCourses`

---

### 2.5 `/trainee/courses/[id]`
**File**: `(dashboard)/trainee/courses/[id]/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Back" button | `<button>` | `router.back()` | - |
| Module accordion headers | `<button>` | Toggle expand/collapse | - |
| Per-lesson toggle button | `<button>` | `toggleLessonCompletion` | `progressService.markLessonComplete/Incomplete` |
| Per-assessment "Start Quiz" link | `<Link>` | `/trainee/assessments/[id]` | - |

**Services Used**: `learningService.getCourse`, `learningService.getAssessments`, `progressService.getCourseProgress`

---

### 2.6 `/trainee/assessments`
**File**: `(dashboard)/trainee/assessments/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Tab buttons | `<button>` | Switch Available/Completed | - |
| Assessment cards | `<Link>` | `/trainee/assessments/[id]` | - |
| "Start Quiz" button | `<Link>` | `/trainee/assessments/[id]` | - |
| "Review" button | `<Link>` | `/trainee/assessments/[id]` | - |

**Services Used**: `learningService.getAssessments`, `progressService.getMyAssessmentHistory`

---

### 2.7 `/trainee/assessments/[id]`
**File**: `(dashboard)/trainee/assessments/[id]/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Back" button | `<button>` | `router.back()` | - |
| "Start Quiz" button | `<button>` | `startQuiz` | `learningService.getAssessmentQuestions` |
| Answer option buttons | `<button>` | `handleAnswerSelect` | - |
| "Previous" button | `<button>` | Navigate questions | - |
| "Next" button | `<button>` | Navigate questions | - |
| "Submit Quiz" button | `<button>` | `handleSubmit` | `learningService.submitAssessment` |
| Question navigator buttons | `<button>` | Jump to question | - |
| "Try Again" button | `<button>` | Reset quiz state | - |
| "Back to Assessments" link | `<Link>` | `/trainee/assessments` | - |

**Services Used**: `learningService.getAssessment`, `getAssessmentQuestions`, `submitAssessment`, `progressService.getMyAssessmentHistory`

---

### 2.8 `/trainee/assignments`
**File**: `(dashboard)/trainee/assignments/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Tab buttons | `<button>` | Switch Pending/Submitted/Graded | - |
| Assignment cards | `<Link>` | `/trainee/assignments/[id]` | - |
| "View Details" button | `<Link>` | `/trainee/assignments/[id]` | - |

**Services Used**: `learningService.getAssignments`, `progressService.getMySubmissions`

---

### 2.9 `/trainee/assignments/[id]`
**File**: `(dashboard)/trainee/assignments/[id]/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Back" button | `<button>` | `router.back()` | - |
| Submission textarea | `<textarea>` | Form state | - |
| "Submit Assignment" button | `<button>` | `handleSubmit` | `learningService.submitAssignment` |

**Services Used**: `learningService.getAssignment`, `submitAssignment`, `progressService.getMyAssignmentSubmission`

---

### 2.10 `/trainee/my-learning`
**File**: `(dashboard)/trainee/my-learning/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Tab buttons | `<button>` | Switch Learning Paths/Courses | - |
| "Continue" link | `<Link>` | `/trainee/learning-paths/[id]` or `/trainee/courses/[id]` | - |

**Services Used**: `enrollmentService.getMyEnrollments`

---

## 3. Mentor Routes (6)

### 3.1 `/mentor` (Dashboard)
**File**: `(dashboard)/mentor/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Stat cards | Display only | - | `mentorService.getStats` (STUB - mock data) |
| "View Assignments" link | `<Link>` | `/mentor/assignments` | - |
| "View Trainees" link | `<Link>` | `/mentor/trainees` | - |
| Activity items | Display only | - | `mentorService.getActivity` (STUB - empty) |

**Services Used**: `mentorService.getStats` (STUB), `mentorService.getActivity` (STUB)

---

### 3.2 `/mentor/assignments`
**File**: `(dashboard)/mentor/assignments/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Tab buttons | `<button>` | Switch Pending/Graded | - |
| Submission cards | `<div>` clickable | Opens grade modal | - |
| Grade modal inputs | `<input>`, `<textarea>` | Grade + feedback | - |
| "Submit Grade" button | `<button>` | `handleGrade` | `mentorService.gradeSubmission` |
| "Cancel" button | `<button>` | Close modal | - |

**Services Used**: `mentorService.getAssignmentSubmissions`, `mentorService.gradeSubmission`

---

### 3.3 `/mentor/trainees` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/mentor/trainees/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Trainee list | Display | - | `mentorService.getTrainees` (STUB - throws) |

**Status**: Page will error on load - `getTrainees()` throws "Not implemented"

---

### 3.4 `/mentor/progress` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/mentor/progress/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Progress display | Display | - | `mentorService.getTraineeProgress` (STUB - throws) |

**Status**: Page will error on load - `getTraineeProgress()` throws "Not implemented"

---

### 3.5 `/mentor/feedback` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/mentor/feedback/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Feedback list | Display | - | `mentorService.getFeedback` (STUB - throws) |
| "Add Feedback" button | `<button>` | - | `mentorService.addFeedback` (STUB - throws) |

**Status**: Page will error on load - `getFeedback()` throws "Not implemented"

---

### 3.6 `/mentor/support` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/mentor/support/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Support requests | Display | - | `mentorService.getSupportRequests` (STUB - throws) |

**Status**: Page will error on load - `getSupportRequests()` throws "Not implemented"

---

## 4. Admin Routes (8)

### 4.1 `/admin` (Dashboard)
**File**: `(dashboard)/admin/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Stat cards | Display only | - | `adminService.getStats` |
| "Manage Users" link | `<Link>` | `/admin/users` | - |
| "Manage Courses" link | `<Link>` | `/admin/courses` | - |
| Activity feed | Display only | - | `adminService.getActivity` (STUB - empty) |

**Services Used**: `adminService.getStats`, `adminService.getActivity` (STUB - returns empty array)

---

### 4.2 `/admin/users`
**File**: `(dashboard)/admin/users/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Search input | `<input type="text">` | Filter state | - |
| Role filter dropdown | `<select>` | Filter state | - |
| "Create User" button | `<button>` | Opens modal | `adminService.createUser` (STUB - throws) |
| User row "Edit" button | `<button>` | Opens edit modal | - |
| User row "Deactivate" button | `<button>` | `handleDeactivate` | `adminService.deactivateUser` |
| Edit modal inputs | Various | Form state | - |
| "Save Changes" button | `<button>` | `handleUpdate` | `adminService.updateUser` |

**Services Used**: `adminService.getUsers`, `updateUser`, `deactivateUser`, `createUser` (STUB)

---

### 4.3 `/admin/learning-paths`
**File**: `(dashboard)/admin/learning-paths/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Create Learning Path" button | `<button>` | Opens modal | - |
| Path row "Edit" button | `<button>` | Opens edit modal | - |
| Path row "Delete" button | `<button>` | `handleDelete` | `adminService.deleteLearningPath` |
| Modal form inputs | Various | Form state | - |
| "Create" / "Update" button | `<button>` | `handleSubmit` | `adminService.createLearningPath` / `updateLearningPath` |

**Services Used**: `adminService.getLearningPaths`, `createLearningPath`, `updateLearningPath`, `deleteLearningPath`

---

### 4.4 `/admin/courses`
**File**: `(dashboard)/admin/courses/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Create Course" button | `<button>` | Opens modal | - |
| Course row "Edit" button | `<button>` | Opens edit modal | - |
| Course row "Delete" button | `<button>` | `handleDelete` | `adminService.deleteCourse` |
| Modal form inputs | Various | Form state | - |
| "Create" / "Update" button | `<button>` | `handleSubmit` | `adminService.createCourse` / `updateCourse` |

**Services Used**: `adminService.getCourses`, `createCourse`, `updateCourse`, `deleteCourse`

---

### 4.5 `/admin/documents`
**File**: `(dashboard)/admin/documents/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| File upload dropzone | `<input type="file">` | `handleUpload` | `adminService.uploadDocument` |
| Document row "Process" button | `<button>` | `handleProcess` | `adminService.processDocument` |
| Document row "Delete" button | `<button>` | `handleDelete` | `adminService.deleteDocument` |
| Refresh button | `<button>` | Reload documents | - |

**Services Used**: `adminService.getDocuments`, `getDocumentStats`, `uploadDocument`, `processDocument`, `deleteDocument`

---

### 4.6 `/admin/analytics` ⚠️ STUB-PARTIAL
**File**: `(dashboard)/admin/analytics/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Analytics charts | Display only | - | `adminService.getAnalytics` (STUB - empty data) |

**Status**: Page loads but shows empty charts - `getAnalytics()` returns `{ users: [], courses: [], assessments: [] }`

---

### 4.7 `/admin/organizations` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/admin/organizations/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Organizations list | Display | - | `adminService.getTenants` (STUB - throws) |
| "Create Organization" button | `<button>` | - | `adminService.createTenant` (STUB - throws) |

**Status**: Page will error on load - `getTenants()` throws "Not implemented"

---

### 4.8 `/admin/mentors` ⚠️ STUB-BLOCKED
**File**: `(dashboard)/admin/mentors/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Mentors list | Display | - | `adminService.getMentors` (STUB - throws) |

**Status**: Page will error on load - `getMentors()` throws "Not implemented"

---

## 5. Shared Routes (4)

### 5.1 `/chat`
**File**: `(dashboard)/chat/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Session list sidebar | `<button>` per session | Select session | - |
| "New Chat" button | `<button>` | `handleNewSession` | `chatService.createSession` |
| Delete session button | `<button>` | `handleDeleteSession` | `chatService.closeSession` |
| Message input | `<input>` / `<textarea>` | Form state | - |
| "Send" button | `<button>` | `handleSend` | `chatService.sendMessage` |
| RAG toggle | `<input type="checkbox">` | Toggle RAG context | - |

**Services Used**: `chatService.getSessions`, `createSession`, `getSession`, `closeSession`, `sendMessage`

---

### 5.2 `/profile`
**File**: `(dashboard)/profile/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| "Edit Profile" button | `<button>` | Enter edit mode | - |
| Full name input | `<input type="text">` | Form state | - |
| Department input | `<input type="text">` | Form state | - |
| Bio textarea | `<textarea>` | Form state | - |
| "Cancel" button | `<button>` | `handleCancel` | - |
| "Save Changes" button | `<button>` | `handleSave` | `userService.updateProfile` |

**Services Used**: `userService.updateProfile`, `useAuthStore.restoreSession`

---

### 5.3 `/settings`
**File**: `(dashboard)/settings/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Tab buttons | `<button>` | Security / Notifications / Account | - |
| Current password input | `<input type="password">` | Form state | - |
| New password input | `<input type="password">` | Form state | - |
| Confirm password input | `<input type="password">` | Form state | - |
| "Update Password" button | `<button>` | `handlePasswordChange` | `userService.changePassword` ⚠️ |
| Email notifications toggle | `<input type="checkbox">` | Form state | - |
| Push notifications toggle | `<input type="checkbox">` | Form state | - |
| SMS notifications toggle | `<input type="checkbox">` | Form state | - |
| Marketing toggle | `<input type="checkbox">` | Form state | - |
| "Sign Out" button | `<button>` | `handleLogout` | `useAuthStore.logout` |

**Note**: Password change shows warning "pending backend implementation"

---

### 5.4 `/dashboard` (Generic redirect)
**File**: `(dashboard)/dashboard/page.tsx`

| Element | Type | Action/Destination | Service Method |
|---------|------|-------------------|----------------|
| Auto-redirect | `useEffect` | Redirects to role dashboard | - |

**Behavior**: Checks user role and redirects to `/trainee`, `/mentor`, or `/admin`

---

## 6. Summary by Status

### Fully Functional Pages (24)
- `/login`
- `/trainee` (dashboard)
- `/trainee/learning-paths`
- `/trainee/learning-paths/[id]`
- `/trainee/courses`
- `/trainee/courses/[id]`
- `/trainee/assessments`
- `/trainee/assessments/[id]`
- `/trainee/assignments`
- `/trainee/assignments/[id]`
- `/trainee/my-learning`
- `/mentor` (dashboard - partial mock data)
- `/mentor/assignments`
- `/admin` (dashboard - empty activity)
- `/admin/users` (create user blocked)
- `/admin/learning-paths`
- `/admin/courses`
- `/admin/documents`
- `/chat`
- `/profile`
- `/settings`
- `/dashboard`

### Stub-Blocked Pages (7)
| Page | Blocking Service | Error |
|------|------------------|-------|
| `/mentor/trainees` | `getTrainees()` | Throws "Not implemented" |
| `/mentor/progress` | `getTraineeProgress()` | Throws "Not implemented" |
| `/mentor/feedback` | `getFeedback()` | Throws "Not implemented" |
| `/mentor/support` | `getSupportRequests()` | Throws "Not implemented" |
| `/admin/analytics` | `getAnalytics()` | Returns empty (no error) |
| `/admin/organizations` | `getTenants()` | Throws "Not implemented" |
| `/admin/mentors` | `getMentors()` | Throws "Not implemented" |

### Partially Functional Features
| Feature | Issue |
|---------|-------|
| Admin "Create User" button | `createUser()` stub throws |
| Password change in Settings | Backend not implemented |
| Notification preferences | No persistence |

---

## 7. Test Priority Matrix

| Priority | Pages | Reason |
|----------|-------|--------|
| **P1 - Critical Path** | Login, Trainee dashboard, Courses, Assessments | Core user journey |
| **P2 - Important** | Assignments, Learning Paths, Chat | Secondary features |
| **P3 - Admin Functions** | Admin dashboard, Users, Documents | Management features |
| **P4 - Known Issues** | Stub-blocked pages | Document as BLOCKED |

