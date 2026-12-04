# Playwright Defect Report
**AI Workforce Academy — E2E Testing Defects**  
**Date:** 2026-12-03  
**Tester:** Playwright Automated Suite

---

## Defect Summary

| ID | Severity | Component | Status |
|----|----------|-----------|--------|
| DEF-001 | Medium | Auth — Session Persistence | Open |
| DEF-002 | Low | Auth — Logout UI | Open |
| DEF-003 | Low | Test Infrastructure — Cold Start | Open |
| DEF-004 | Medium | Test Infrastructure — GPU Crash | Open |
| DEF-005 | High | Backend — Stub-Blocked Routes (6) | Open |
| DEF-006 | Low | UI — Touch Target Sizes | Open |
| DEF-007 | Low | UI — Footer Component Missing | Open |
| DEF-008 | Medium | Data — Empty State (No Seeded Content) | Open |

---

## DEF-001: Session Not Persisting After Hard Reload

**Severity:** Medium  
**Component:** Authentication — Session Persistence  
**Test:** `02-authentication.spec.ts → should maintain session after page reload`  
**Viewports Affected:** Desktop Chrome, Laptop  

### Description
After a successful login, navigating with `page.reload()` causes a timeout — the page never settles into a networkidle state within 30 seconds. The JWT token stored in localStorage is not being read and the app does not redirect back to the authenticated route.

### Steps to Reproduce
1. Login as any user (Trainee/Mentor/Admin)
2. Wait for redirect to role dashboard
3. Reload the page (F5 / hard refresh)
4. Observe timeout — page does not restore authenticated state

### Expected Behavior
JWT token is read from localStorage on page load; user remains on their dashboard.

### Actual Behavior
Page reload triggers timeout. App appears to either not read localStorage on mount, or the networkidle state is never reached (infinite spinner or redirect loop).

### Impact
If this affects production: users lose session on every page reload — requiring re-login constantly. This is a usability-critical issue.

### Investigation Hints
- Check `useAuthStore` initialization — does it hydrate from localStorage synchronously?
- Check if `waitUntil: 'networkidle'` is too strict for a page with long-polling or websocket connections
- The JWT may be stored but the hydration happens after the Playwright reload timeout fires

---

## DEF-002: Logout Button Not Found by Locator

**Severity:** Low  
**Component:** Auth — Logout UI  
**Test:** `02-authentication.spec.ts → should logout and redirect to login`  

### Description
The test locates `button:has-text("Sign Out"), button:has-text("Logout")` but neither is found within 5 seconds. The logout test is skipped rather than failing.

### Steps to Reproduce
1. Login as any role
2. Inspect the dashboard for a logout/sign-out element
3. Observe that the button text or element type differs from expected

### Expected Behavior
Logout button is a `<button>` element with visible text "Sign Out" or "Logout".

### Actual Behavior
Logout is likely triggered via a dropdown menu icon, avatar click, or uses a different label (e.g., "Log out", "Exit").

### Fix
Inspect the actual DOM in a running browser to identify the correct locator and update the test.

---

## DEF-003: First Test Cold-Start Timeout

**Severity:** Low  
**Component:** Test Infrastructure  
**Tests:** `03-trainee-workflows.spec.ts → should navigate trainee dashboard`  

### Description
The first test in the Trainee Workflows describe block consistently times out at 60 seconds. All subsequent tests in the same block pass within normal time limits.

### Root Cause
On cold browser start, the first `loginAsTrainee()` call takes ~40-50s:
1. Browser launch (~5s)
2. Navigate to `/login` and wait for DOM (~5s)
3. Fill credentials and submit (~2s)
4. Wait 15s for URL redirect (hardcoded in fixture)
5. `page.goto('/trainee', waitUntil: 'networkidle')` (~10s)

Total: ~37s+, within the 60s limit in theory, but the cumulative wait can spike on slow machines.

### Fix
Increase first-test timeout to 120s, or reduce the 15s redirect wait in `auth.fixture.ts` with a smarter `waitForURL` condition.

---

## DEF-004: Chromium GPU Worker Crash on Tablet/Mobile

**Severity:** Medium  
**Component:** Test Infrastructure — Multi-viewport  
**Tests:** Tablet/Mobile login form test  

### Description
Worker process exits unexpectedly with `code=3221225794` (Windows: `0xC0000142` — DLL initialization failure) when running Tablet and Mobile viewports back-to-back.

### Impact
Login form tests cannot run on Tablet/Mobile viewport — these test results are missing from multi-viewport coverage.

### Fix
Add `--disable-gpu` or `--disable-gpu-sandbox` to Playwright Chromium launch args in `playwright.config.ts`:
```typescript
use: {
  launchOptions: {
    args: ['--disable-gpu'],
  },
}
```

---

## DEF-005: 6 Stub-Blocked Backend Routes

**Severity:** High (Product)  
**Component:** Backend — Service Layer  

### Description
Six frontend routes attempt to call backend service methods that are not yet implemented (service stubs return errors). These routes are non-functional:

| Route | Role | Missing Implementation |
|-------|------|----------------------|
| `/mentor/trainees` | Mentor | Mentor trainee listing service |
| `/mentor/progress` | Mentor | Mentor progress tracking service |
| `/mentor/feedback` | Mentor | Mentor feedback service |
| `/mentor/support` | Mentor | Mentor support service |
| `/admin/organizations` | Admin | Organization management service |
| `/admin/mentors` | Admin | Mentor management via admin service |

### Impact
Mentor users have 4 of 6 navigation items non-functional. Admin users have 2 of 7 items non-functional.

### Recommended Fix
Implement the stub service methods or add graceful "Coming Soon" states to the frontend to prevent user confusion.

---

## DEF-006: Touch Targets Below 44px Minimum

**Severity:** Low  
**Component:** UI — Responsive/Accessibility  
**Test:** `07-shared-responsive.spec.ts → Touch targets size (Tablet)`  

### Description
On Tablet viewport (768×1024), several interactive elements have bounding boxes smaller than the WCAG 2.5.5 / Apple HIG recommended minimum of 44×44px.

### Impact
Difficult to tap on mobile and tablet devices, reducing usability for touch users.

### Recommended Fix
Add `min-height: 44px; min-width: 44px` to button/link styles, or use padding to ensure minimum target size without changing visual design.

---

## DEF-007: Footer Component Absent in Dashboard Layout

**Severity:** Low  
**Component:** UI — Layout  
**Test:** `07-shared-responsive.spec.ts → Footer component`  

### Description
No `<footer>` element is present on dashboard routes (`/trainee`, `/mentor`, `/admin`). This may be intentional for an app-style dashboard layout, but should be confirmed.

### Note
Marketing/public pages may have footers — only dashboard routes were tested. Mark as WONTFIX if dashboard footer-less design is intentional.

---

## DEF-008: No Seeded Content Data (Empty States Throughout)

**Severity:** Medium  
**Component:** Test Data  
**Tests:** Trainee courses, learning paths, assessments, assignments — all show empty lists  

### Description
The test database has users (Trainee/Mentor/Admin) but no courses, learning paths, assessments, or assignments seeded. All list pages show empty states, and detail-page navigation tests are skipped because there are no items to click.

### Impact
Large portions of the trainee workflow cannot be fully tested end-to-end:
- Course detail page not tested
- Assessment detail / quiz flow not tested
- Assignment submission flow not tested
- Learning path enrollment not tested

### Fix
Extend `seed_e2e_test_users.py` to also seed:
1. 2–3 learning paths
2. 3–5 courses (each in a learning path)
3. 1–2 assessments
4. 1–2 assignments (assigned to qa.trainee)

---

## Defect Status Overview

| ID | Title | Severity | Category | Action |
|----|-------|----------|----------|--------|
| DEF-001 | Session not persisting after reload | Medium | Product Bug | Investigate auth store hydration |
| DEF-002 | Logout button locator mismatch | Low | Test Fix | Update locator |
| DEF-003 | First test cold-start timeout | Low | Test Fix | Increase timeout to 120s |
| DEF-004 | GPU worker crash on Tablet/Mobile | Medium | Test Fix | Add `--disable-gpu` |
| DEF-005 | 6 stub-blocked routes | High | Product | Implement missing services |
| DEF-006 | Touch targets below 44px | Low | UI/A11y | Add min-height padding |
| DEF-007 | Footer absent in dashboard | Low | Product | Confirm intentional |
| DEF-008 | No seeded content data | Medium | Test Data | Extend seed script |
