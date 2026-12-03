# Phase 10C: Defect Fix Report

**Date**: 2026-12-03
**Phase**: 10C — Defect Triage, Repair & Regression Testing
**Status**: COMPLETE (6 fixed, 1 WONTFIX, 1 deferred)

---

## Defect Summary

| ID | Title | Severity | Status | Root Cause |
|----|-------|----------|--------|------------|
| DEF-001 | networkidle wait strategy causes flaky navigation | Critical | FIXED | `waitUntil: 'networkidle'` never settles in SPAs with long-polling/SSE |
| DEF-002 | Logout button not found during authentication tests | Critical | FIXED | Selector mismatch — no `data-testid` on logout button |
| DEF-003 | First-test timeout in workflow specs | High | FIXED | Default 60s timeout too tight for cold-start browser + auth flow |
| DEF-004 | GPU rendering errors in headless Chromium | High | FIXED | Missing `--disable-gpu` in Playwright launch options |
| DEF-005 | Stub-blocked mentor/admin routes (6 pages) | Medium | DEFERRED | Frontend services return `[]` stubs; backend APIs not built |
| DEF-006 | Touch targets below 44px WCAG minimum | Medium | FIXED | Button component lacked `min-h`/`min-w` constraints |
| DEF-007 | Footer component not found on dashboard | Low | WONTFIX | Intentional design — dashboard layout has no `<footer>` element |
| DEF-008 | Empty database causes detail-page test SKIPs | High | FIXED | No seed data for learning paths, courses, assessments, assignments |

---

## Fix Details

### DEF-001: networkidle Wait Strategy (FIXED)

**Files modified** (11 files):
- `e2e/fixtures/auth.fixture.ts`
- `e2e/tests/01-route-discovery.spec.ts`
- `e2e/tests/02-authentication.spec.ts`
- `e2e/tests/03-trainee-workflows.spec.ts`
- `e2e/tests/04-mentor-workflows.spec.ts`
- `e2e/tests/05-admin-workflows.spec.ts`
- `e2e/tests/06-ai-document-tests.spec.ts`
- `e2e/tests/07-shared-responsive.spec.ts`
- `e2e/setup/create-test-users.ts`
- `e2e/utils/helpers.ts`
- `e2e/utils/test-data.ts`

**Change**: Replaced ALL `waitUntil: 'networkidle'` with `waitUntil: 'domcontentloaded'` and all `waitForLoadState('networkidle')` with `waitForLoadState('domcontentloaded')`.

**Rationale**: SPAs with SSE/long-polling connections never reach `networkidle` state. The `domcontentloaded` event fires reliably when the DOM is parsed, and element-specific waits handle dynamic content.

---

### DEF-002: Logout Button Locator (FIXED)

**Files modified** (3 files):
- `frontend/src/components/layout/DashboardHeader.tsx` — Added `data-testid="logout-button"` to the logout Button
- `frontend/e2e/fixtures/auth.fixture.ts` — Rewrote logout helper to use `[data-testid="logout-button"]` selector
- `frontend/e2e/tests/02-authentication.spec.ts` — Updated logout test to use the same selector

**Rationale**: The original selector `button:has-text("Logout")` failed on mobile because the text is hidden via `hidden md:inline`. A `data-testid` attribute is viewport-independent.

---

### DEF-003: First-Test Timeout (FIXED)

**Files modified** (5 files):
- `e2e/tests/03-trainee-workflows.spec.ts`
- `e2e/tests/04-mentor-workflows.spec.ts`
- `e2e/tests/05-admin-workflows.spec.ts`
- `e2e/tests/06-ai-document-tests.spec.ts`
- `e2e/tests/07-shared-responsive.spec.ts`

**Change**: Increased `test.setTimeout()` from `60000` to `120000` (120s) in all workflow and shared test describe blocks.

**Rationale**: The first test in each spec file pays a cold-start penalty (browser launch + auth flow + first navigation). 60s was insufficient for CI environments.

---

### DEF-004: GPU Rendering Errors (FIXED)

**File modified**: `frontend/playwright.config.ts`

**Change**: Added `'--disable-gpu'` to `launchOptions.args` in the Playwright config `use` block.

**Rationale**: Headless Chromium on Windows triggers GPU process errors without this flag. The flag is standard for headless CI environments.

---

### DEF-005: Stub-Blocked Routes (DEFERRED)

**Investigation findings**:
- 6 frontend pages are **fully built** with complete UI: mentor/trainees, mentor/progress, mentor/feedback, mentor/support, admin/organizations, admin/mentors
- The issue is entirely **backend** — missing API endpoints
- Frontend services (`mentorService.ts`, `adminService.ts`) have stub methods returning `[]`
- Building these APIs requires new routers, repositories, services, and permissions

**Decision**: Deferred — requires user approval before expanding scope to build backend APIs. No code changes made.

---

### DEF-006: Touch Targets Below 44px (FIXED)

**File modified**: `frontend/src/components/ui/Button.tsx`

**Change**: Added `min-h-[44px] min-w-[44px]` to the Button component's base Tailwind classes.

**Rationale**: WCAG 2.5.8 (Target Size) recommends a minimum 44x44px touch target. The Button component is the primary interactive element used across the application.

---

### DEF-007: Footer Not Found (WONTFIX)

**Rationale**: The dashboard layout intentionally omits a `<footer>` element. The Playwright test already reports this as `PARTIAL` with an explanatory note ("Footer may not exist in dashboard layout"). This is correct behavior.

---

### DEF-008: Empty Database / Missing Seed Data (FIXED)

**File modified**: `backend/scripts/seed_e2e_test_users.py`

**Changes**:
1. Added imports for all content models (LearningPath, Course, Module, Lesson, Assessment, AssessmentQuestion, Assignment, UserAssignment)
2. Added `seed_content_data()` function that creates:
   - 2 published Learning Paths ("QA Python Fundamentals Path", "QA Advanced Data Science Path")
   - 3 published Courses linked to learning paths
   - 5 Modules with 10 Lessons (with HTML content)
   - 2 published Assessments with 6 multiple-choice questions
   - 2 published Assignments with UserAssignment records for the trainee
3. Added `_get_or_create()` helper for idempotent record creation
4. Integrated content seeding into the main `seed_test_users()` flow
5. Changed `created_users` from list to dict for role-based access

**Rationale**: Trainee workflow tests at lines 207-377 of `03-trainee-workflows.spec.ts` skip detail page tests when no content cards are found. With seed data, these tests can exercise full navigation to detail pages.

**Data safety**: All content prefixed with "QA" for easy identification. Uses `_get_or_create()` for idempotent re-runs. No production data affected.
