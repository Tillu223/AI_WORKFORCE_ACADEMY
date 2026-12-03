# Web Application Visual Test Plan

**Date**: 2026-12-03  
**Application**: AI Workforce Academy  
**Purpose**: Manual visual testing checklist for all user roles and features

---

## Prerequisites

### Environment Setup
- [ ] Backend running on `http://localhost:8000`
- [ ] Frontend running on `http://localhost:3000`
- [ ] Database seeded with test data
- [ ] Test users created for each role

### Test Users (Create Before Testing)
| Role | Email | Password |
|------|-------|----------|
| Trainee | trainee@test.com | TestPass123! |
| Mentor/Instructor | mentor@test.com | TestPass123! |
| Admin/HR | admin@test.com | TestPass123! |

---

## 1. Authentication Flow

### 1.1 Login Page
- [ ] Navigate to `/login`
- [ ] Verify login form displays with email and password fields
- [ ] Verify "Sign In" button is present
- [ ] Test with invalid credentials - error message displays
- [ ] Test with valid trainee credentials - redirects to trainee dashboard
- [ ] Test with valid admin credentials - redirects to admin dashboard

### 1.2 Logout
- [ ] Click logout button in navigation
- [ ] Verify redirect to login page
- [ ] Verify protected pages redirect to login when accessed

### 1.3 Session Persistence
- [ ] Login and refresh page - session maintained
- [ ] Close browser and reopen - session state checked

---

## 2. Trainee Role Testing

### 2.1 Trainee Dashboard (`/trainee`)
- [ ] Dashboard loads without errors
- [ ] Welcome message displays with user name
- [ ] Statistics cards show (enrolled courses, completed, in progress)
- [ ] Recent activity section displays
- [ ] Quick action buttons work

### 2.2 My Learning Page (`/trainee/my-learning`)
- [ ] Page loads with enrolled courses list
- [ ] Progress bars display correctly
- [ ] Empty state shows if no enrollments
- [ ] Course cards link to course detail pages

### 2.3 Learning Paths (`/trainee/learning-paths`)
- [ ] Available learning paths list displays
- [ ] Learning path cards show title, description, course count
- [ ] "View Details" links work
- [ ] Enrollment status displayed for each path

### 2.4 Learning Path Detail (`/trainee/learning-paths/[id]`)
- [ ] Path title and description display
- [ ] Course list shows all courses in path
- [ ] Progress percentage displays if enrolled
- [ ] "Enroll" button appears if not enrolled
- [ ] Clicking Enroll successfully enrolls user
- [ ] "Unenroll" option available if enrolled

### 2.5 Courses (`/trainee/courses`)
- [ ] Available courses list displays
- [ ] Course cards show title, description, duration
- [ ] Filter/search functionality (if implemented)

### 2.6 Course Detail (`/trainee/courses/[id]`)
- [ ] Course title and description display
- [ ] Module list with lessons displays
- [ ] Lesson completion checkboxes functional
- [ ] Progress bar updates when lessons completed
- [ ] Assessment links display if available
- [ ] "Mark Complete" toggles work

### 2.7 Assessments (`/trainee/assessments`)
- [ ] Assessment list displays
- [ ] Shows assessment title, time limit, passing score
- [ ] "Start" button for available assessments

### 2.8 Assessment Taking (`/trainee/assessments/[id]`)
- [ ] Assessment instructions display
- [ ] "Start Assessment" button works
- [ ] Questions display one at a time or all at once
- [ ] Answer selection works (radio/checkbox)
- [ ] Timer displays (if time-limited)
- [ ] Submit button works
- [ ] Results display after submission
- [ ] Score, percentage, pass/fail status shown
- [ ] Attempt history displays previous attempts

### 2.9 Assignments (`/trainee/assignments`)
- [ ] Assignment list displays
- [ ] Shows title, due date, status
- [ ] Overdue assignments highlighted

### 2.10 Assignment Detail (`/trainee/assignments/[id]`)
- [ ] Assignment title and instructions display
- [ ] Due date and time remaining shown
- [ ] Text area for submission
- [ ] "Submit" button works
- [ ] Submission confirmation displays
- [ ] Previous submission shown if exists
- [ ] Grade and feedback display if graded
- [ ] Submission history shows (if multiple attempts)

### 2.11 AI Assistant Chat (`/trainee/chat`)
- [ ] Chat interface loads
- [ ] Message input field works
- [ ] Send message button works
- [ ] AI response displays (simulated response OK for now)
- [ ] Chat history persists in session
- [ ] New chat session creation works

---

## 3. Mentor/Instructor Role Testing

### 3.1 Mentor Dashboard (`/mentor`)
- [ ] Dashboard loads without errors
- [ ] Assigned trainees count displays
- [ ] Pending reviews count displays
- [ ] Recent activity section works

### 3.2 Trainee Management
- [ ] View list of assigned trainees
- [ ] Click trainee to view their progress
- [ ] Progress details display correctly

### 3.3 Assignment Grading
- [ ] View pending submissions
- [ ] Open submission for review
- [ ] Enter score and feedback
- [ ] Submit grade successfully
- [ ] Graded status updates

---

## 4. Admin/HR Role Testing

### 4.1 Admin Dashboard (`/admin`)
- [ ] Dashboard loads with ProtectedRoute
- [ ] Statistics overview displays
- [ ] User count, course count, enrollment count shown
- [ ] Quick action buttons work

### 4.2 Learning Paths Management (`/admin/learning-paths`)
- [ ] Learning paths list displays
- [ ] "Create New" button available
- [ ] Edit existing path works
- [ ] Delete path works (with confirmation)
- [ ] Add/remove courses from path

### 4.3 Course Management (if implemented)
- [ ] Course list displays
- [ ] Create new course
- [ ] Edit course details
- [ ] Add modules and lessons
- [ ] Publish/unpublish course

### 4.4 User Management (if implemented)
- [ ] User list displays
- [ ] Filter by role
- [ ] View user details
- [ ] Edit user role
- [ ] Deactivate user

### 4.5 Assessment Management (if implemented)
- [ ] Create new assessment
- [ ] Add questions
- [ ] Set passing score
- [ ] Publish assessment

### 4.6 Assignment Management (if implemented)
- [ ] Create new assignment
- [ ] Set due date
- [ ] Assign to users/groups
- [ ] View submission statistics

---

## 5. Cross-Cutting Concerns

### 5.1 Navigation
- [ ] Main navigation works for all roles
- [ ] Breadcrumbs display correctly
- [ ] Back buttons work
- [ ] Logo links to appropriate dashboard

### 5.2 Responsive Design
- [ ] Test on desktop (1920x1080)
- [ ] Test on tablet (768x1024)
- [ ] Test on mobile (375x667)
- [ ] Navigation collapses on mobile
- [ ] Forms usable on mobile

### 5.3 Error Handling
- [ ] 404 page displays for invalid routes
- [ ] API error messages display appropriately
- [ ] Loading states show during data fetch
- [ ] Empty states show when no data

### 5.4 Accessibility
- [ ] Tab navigation works
- [ ] Focus indicators visible
- [ ] Form labels associated with inputs
- [ ] Error messages accessible
- [ ] Sufficient color contrast

---

## 6. Known Limitations (Simulated Features)

The following features are simulated and will return mock data:

### 6.1 AI Chat Responses
- **Expected**: Generic responses like "Thank you for your question..."
- **Actual Production**: Will use AWS Bedrock Claude for real AI responses

### 6.2 Document Upload
- **Expected**: Success message with fake S3 URL
- **Actual Production**: Will upload to real AWS S3 bucket

### 6.3 Document Search (RAG)
- **Expected**: Basic similarity results using hash-based mock embeddings
- **Actual Production**: Will use AWS Bedrock Titan embeddings for semantic search

---

## 7. Test Execution Checklist

### Pre-Test
- [ ] Clear browser cache and cookies
- [ ] Ensure clean database state
- [ ] Start backend and frontend servers
- [ ] Open browser developer tools (Network tab)

### During Test
- [ ] Check console for JavaScript errors
- [ ] Monitor network requests for failures
- [ ] Take screenshots of issues found
- [ ] Note any performance concerns

### Post-Test
- [ ] Document all issues found
- [ ] Categorize by severity (Critical/High/Medium/Low)
- [ ] Assign to appropriate sprint for fixing
- [ ] Update test status in tracking system

---

## 8. Issue Tracking Template

```markdown
### Issue: [Brief Title]

**Severity**: Critical / High / Medium / Low
**Role**: Trainee / Mentor / Admin / All
**Page**: [URL path]
**Steps to Reproduce**:
1. 
2. 
3. 

**Expected Result**: 
**Actual Result**: 
**Screenshot**: [if applicable]
**Browser/Device**: 
**Notes**: 
```

---

## 9. Sign-Off

| Tester | Role Tested | Date | Status |
|--------|-------------|------|--------|
| | Trainee | | |
| | Mentor | | |
| | Admin | | |

**Final Approval**: _____________________ Date: _____________
