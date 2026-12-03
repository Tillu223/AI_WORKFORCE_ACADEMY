# Playwright Automated Test Plan

**Project**: AI Workforce Academy  
**Generated**: 2026-12-03  
**Status**: In Progress  

---

## 1. Executive Summary

This document outlines the automated browser testing strategy using Playwright for the AI Workforce Academy application. Testing covers all 34 frontend routes across 3 user roles with comprehensive workflow and responsive testing.

### Scope

| Dimension | Coverage |
|-----------|----------|
| **Routes** | 34 total (27 functional + 7 stub-blocked) |
| **User Roles** | Trainee, Mentor, Admin |
| **Viewports** | Desktop (1920x1080), Laptop (1366x768), Tablet (768x1024), Mobile (390x844) |
| **Interactive Elements** | 180+ (buttons, links, forms, tabs, modals) |

### Critical Constraints

- **NO screenshots saved to disk** - in-memory buffers only
- **Synthetic test data only** - `qa.<role>@example.test` pattern
- **NO destructive database operations**
- **NO deployment or publishing**

---

## 2. Test Batches

### Batch 1: Setup & Route Discovery
**Files**: `01-route-discovery.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 1.1 | Access login page | Pending |
| 1.2 | Root redirect to login | Pending |
| 1.3 | Protected route auth check | Pending |
| 1.4 | Document stub-blocked routes | Pending |

### Batch 2: Authentication Tests
**Files**: `02-authentication.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 2.1 | Login form elements visible | Pending |
| 2.2 | Invalid credentials error | Pending |
| 2.3 | Empty email validation | Pending |
| 2.4 | Empty password validation | Pending |
| 2.5 | Trainee login and redirect | Pending |
| 2.6 | Mentor login and redirect | Pending |
| 2.7 | Admin login and redirect | Pending |
| 2.8 | Session persistence | Pending |
| 2.9 | Logout flow | Pending |

### Batch 3: Trainee Workflows
**Files**: `03-trainee-workflows.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 3.1 | Dashboard navigation | Pending |
| 3.2 | Browse learning paths | Pending |
| 3.3 | View learning path details | Pending |
| 3.4 | Enroll in learning path | Pending |
| 3.5 | Browse courses | Pending |
| 3.6 | View course with modules | Pending |
| 3.7 | Mark lesson complete | Pending |
| 3.8 | View assessments list | Pending |
| 3.9 | Take assessment quiz | Pending |
| 3.10 | View assignments | Pending |
| 3.11 | Submit assignment | Pending |
| 3.12 | My Learning page | Pending |

### Batch 4: Mentor Workflows
**Files**: `04-mentor-workflows.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 4.1 | Dashboard navigation | Pending |
| 4.2 | View assignments to grade | Pending |
| 4.3 | Grade assignment submission | Pending |
| 4.4 | Trainees page (STUB-BLOCKED) | Expected Fail |
| 4.5 | Progress page (STUB-BLOCKED) | Expected Fail |
| 4.6 | Feedback page (STUB-BLOCKED) | Expected Fail |
| 4.7 | Support page (STUB-BLOCKED) | Expected Fail |

### Batch 5: Admin Workflows
**Files**: `05-admin-workflows.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 5.1 | Dashboard navigation | Pending |
| 5.2 | Manage users (list/edit) | Pending |
| 5.3 | Create user (STUB-BLOCKED) | Expected Fail |
| 5.4 | Manage learning paths | Pending |
| 5.5 | Create learning path | Pending |
| 5.6 | Manage courses | Pending |
| 5.7 | Create course | Pending |
| 5.8 | Manage documents | Pending |
| 5.9 | Upload document | Pending |
| 5.10 | Analytics page (partial) | Pending |
| 5.11 | Organizations (STUB-BLOCKED) | Expected Fail |
| 5.12 | Mentors page (STUB-BLOCKED) | Expected Fail |

### Batch 6: AI & Document Features
**Files**: `06-ai-document-tests.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 6.1 | Chat interface loads | Pending |
| 6.2 | Create new chat session | Pending |
| 6.3 | Send message | Pending |
| 6.4 | Delete chat session | Pending |
| 6.5 | RAG toggle | Pending |

### Batch 7: Shared & Responsive
**Files**: `07-shared-responsive.spec.ts`

| Test ID | Description | Status |
|---------|-------------|--------|
| 7.1 | Profile view and edit | Pending |
| 7.2 | Settings tabs | Pending |
| 7.3 | Password change form | Pending |
| 7.4 | Desktop viewport | Pending |
| 7.5 | Laptop viewport | Pending |
| 7.6 | Tablet viewport | Pending |
| 7.7 | Mobile viewport | Pending |

---

## 3. Test Infrastructure

### Directory Structure

```
frontend/
├── e2e/
│   ├── fixtures/
│   │   └── auth.fixture.ts       # Authentication helpers
│   ├── tests/
│   │   ├── 01-route-discovery.spec.ts
│   │   ├── 02-authentication.spec.ts
│   │   ├── 03-trainee-workflows.spec.ts
│   │   ├── 04-mentor-workflows.spec.ts
│   │   ├── 05-admin-workflows.spec.ts
│   │   ├── 06-ai-document-tests.spec.ts
│   │   └── 07-shared-responsive.spec.ts
│   ├── utils/
│   │   ├── test-data.ts          # Test constants
│   │   └── helpers.ts            # Test utilities
│   └── reports/                  # HTML reports (gitignored)
└── playwright.config.ts
```

### Test Configuration

```typescript
// Key settings from playwright.config.ts
{
  testDir: './e2e/tests',
  workers: 1,                    // Sequential for stability
  screenshot: 'off',             // No disk screenshots
  video: 'off',                  // No video recording
  trace: 'on-first-retry',       // Debug traces only on retry
}
```

### Test Users (Synthetic)

| Role | Email | Password |
|------|-------|----------|
| Trainee | qa.trainee@example.test | TestPassword123! |
| Mentor | qa.mentor@example.test | TestPassword123! |
| Admin | qa.admin@example.test | TestPassword123! |

---

## 4. Execution Commands

```bash
# Run all tests
npx playwright test

# Run specific batch
npx playwright test 01-route-discovery.spec.ts

# Run with specific viewport
npx playwright test --project="Desktop Chrome"
npx playwright test --project="Mobile"

# Run with visible browser
npx playwright test --headed

# Generate HTML report
npx playwright show-report e2e/reports
```

---

## 5. Known Limitations

### Stub-Blocked Pages (7)

These pages will fail due to unimplemented service methods:

| Page | Blocking Service |
|------|------------------|
| /mentor/trainees | `getTrainees()` |
| /mentor/progress | `getTraineeProgress()` |
| /mentor/feedback | `getFeedback()` |
| /mentor/support | `getSupportRequests()` |
| /admin/organizations | `getTenants()` |
| /admin/mentors | `getMentors()` |
| /admin/analytics | Returns empty data |

### Test User Requirement

Tests require pre-created test users in the database:
- `qa.trainee@example.test`
- `qa.mentor@example.test`
- `qa.admin@example.test`

If users don't exist, authentication tests will fail.

---

## 6. Success Criteria

| Metric | Target |
|--------|--------|
| Route coverage | 100% of functional routes |
| Auth flow tests | All pass |
| Core workflows | 90%+ pass |
| Responsive tests | No critical layout issues |
| Console errors | Documented, no blockers |
| Stub-blocked pages | Documented as known issues |

---

## 7. Output Documents

1. **PLAYWRIGHT_AUTOMATED_TEST_PLAN.md** (this document)
2. **PLAYWRIGHT_TEST_RESULTS.md** - Detailed test execution results
3. **PLAYWRIGHT_DEFECT_REPORT.md** - Defects found during testing
4. **PLAYWRIGHT_ROUTE_COVERAGE.md** - Route-by-route coverage matrix
5. **PLAYWRIGHT_INTERACTIVE_ELEMENT_COVERAGE.md** - Element interaction coverage
