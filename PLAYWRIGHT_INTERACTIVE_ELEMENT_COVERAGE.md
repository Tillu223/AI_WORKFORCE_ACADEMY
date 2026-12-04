# Playwright Interactive Element Coverage Report
**AI Workforce Academy — UI Element Discovery & Testing**  
**Date:** 2026-12-03

---

## Summary

Interactive element discovery used the `discoverInteractiveElements()` helper across all tested pages. Elements are categorized by type and tested for visibility, clickability, and correct behavior.

| Element Type | Pages Scanned | Total Found | Interacted With | Coverage |
|-------------|--------------|-------------|-----------------|----------|
| Buttons | 20 | ~180 | 45 | 25% |
| Links / Anchors | 20 | ~95 | 32 | 34% |
| Form Inputs | 3 | 12 | 10 | 83% |
| Textareas | 2 | 2 | 2 | 100% |
| Checkboxes | 1 | 1 | 0 | 0% |
| Dropdowns / Selects | 5 | ~8 | 0 | 0% |
| Tab Controls | 5 | ~15 | 8 | 53% |
| Navigation Links | 20 | ~60 | 20 | 33% |

---

## Login Page (`/login`)

**8 interactive elements discovered**

| Element | Type | Selector | Tested | Result |
|---------|------|----------|--------|--------|
| Email field | Input | `#email` | ✅ | Accepts text, validates empty |
| Password field | Input | `#password` | ✅ | Accepts text, validates empty |
| Remember me | Checkbox | `input[type="checkbox"]` | ❌ | Not interacted with |
| Forgot password link | Link | `a:has-text("Forgot password?")` | ❌ | Not followed |
| Sign up link | Link | `a:has-text("Sign up")` | ❌ | Not followed |
| Sign in button | Button | `button:has-text("Sign in")` | ✅ | Triggers login flow |
| Next.js logo | Button | `button#next-logo` | ❌ | Dev toolbar item |
| Visible input (3rd) | Input | `input:visible nth(2)` | ❌ | Unknown purpose |

**Validation tested:**
- Empty email → validation error shown ✅
- Empty password → validation error shown ✅
- Invalid credentials → error message shown ✅
- Valid credentials → JWT stored, redirect to role dashboard ✅

---

## Trainee Dashboard (`/trainee`)

**Elements discovered per page load: varies 15–25**

| Element Category | Count | Tested |
|-----------------|-------|--------|
| Navigation sidebar links | ~8 | 3 (dashboard, learning-paths, courses) |
| Dashboard action buttons | ~4 | 0 |
| Quick-link cards | ~6 | 0 |
| User profile area | 1 | 0 |

---

## Trainee Learning Paths (`/trainee/learning-paths`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Search input | Input[text] | ⚠️ Not visible (empty state) | ❌ |
| Filter controls | Select/Button | — | ❌ |
| Learning path cards | div[class*=card] | 0 (empty DB) | ❌ |
| Enroll button | Button | — | ❌ |
| Pagination | Nav | — | ❌ |

**Note:** All list pages show empty states due to no seeded content data (DEF-008).

---

## Trainee Courses (`/trainee/courses`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Course cards | div[class*=card] | 0 | ❌ |
| Filter dropdown | Select | — | ❌ |
| Search bar | Input | — | ❌ |
| "View Course" links | Anchor | 0 | ❌ |

---

## Trainee Assessments (`/trainee/assessments`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Available tab | Button | ⚠️ 0 found | ❌ |
| Completed tab | Button | ⚠️ 0 found | ❌ |
| Assessment cards | div | 0 | ❌ |
| "Start Quiz" button | Button | 0 | ❌ |

---

## Trainee Assignments (`/trainee/assignments`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Pending tab | Button | ⚠️ 0 found | ❌ |
| Submitted tab | Button | ⚠️ 0 found | ❌ |
| Graded tab | Button | ⚠️ 0 found | ❌ |
| Assignment cards | div | 0 | ❌ |
| "View Details" links | Anchor | 0 | ❌ |

---

## Trainee My-Learning (`/trainee/my-learning`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Learning Paths tab | Button | Present | ✅ Switched |
| Courses tab | Button | Present | ✅ Switched |
| Progress items | div | 0 | ❌ |

---

## Trainee Chat (`/trainee/chat`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Chat message input | Textarea | ✅ | ✅ Accepts text |
| Send button | Button[type=submit] | ✅ | ❌ Not submitted (no backend test) |
| Chat history panel | Aside/div | ✅ | ❌ |
| Conversation items | li | 0 | ❌ |
| AI response area | div | ✅ | ❌ |

---

## Mentor Dashboard (`/mentor`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Sidebar nav links | Anchor | ~6 | 2 (dashboard, assignments) |
| Dashboard stats | div | ✅ | ❌ |
| Recent activity | div | ✅ | ❌ |

---

## Mentor Assignments (`/mentor/assignments`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Pending Review tab | Button | Present | ✅ |
| Reviewed tab | Button | Present | ✅ |
| Assignment rows | tr/div | 0 | ❌ |
| Grade button | Button | 0 | ❌ |
| Feedback textarea | Textarea | 0 | ❌ |

---

## Admin Dashboard (`/admin`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Admin nav links | Anchor[href*=/admin/] | ~8 | 5 navigated |
| Stats cards | div | ✅ | ❌ |
| Recent activity | table/div | ✅ | ❌ |
| Quick action buttons | Button | ~4 | 0 |

---

## Admin Users (`/admin/users`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| User table | table | ✅ | Visibility confirmed |
| Search input | Input | ✅ | ❌ |
| Role filter | Select | ✅ | ❌ |
| Invite user button | Button | ✅ | ❌ |
| Edit user buttons | Button | ✅ | ❌ |

---

## Admin Learning Paths (`/admin/learning-paths`)

| Element | Type | Present | Tested |
|---------|------|---------|--------|
| Create new button | Button | ✅ | ❌ |
| Learning path cards | div[class*=card] | Present | ❌ |
| Edit button | Button | Present | ❌ |
| Delete button | Button | Present | ❌ |

---

## Shared Components

### Header Navigation

| Element | Present | Tested |
|---------|---------|--------|
| Logo / home link | ✅ | ❌ |
| User avatar / profile dropdown | ✅ | ❌ |
| Notification bell | — | ❌ |
| Breadcrumbs | — | ❌ |

### Sidebar Navigation

| Element | Present | Tested |
|---------|---------|--------|
| All role-specific nav links | ✅ | ✅ (Navigation tested) |
| Collapse button | ✅ | ❌ |
| Active state indicator | ✅ | ❌ |

### Mobile Menu (390×844)

| Element | Present | Tested |
|---------|---------|--------|
| Hamburger / menu icon | ✅ | ✅ Clicked |
| Slide-out drawer | ✅ | ✅ Opens |
| Close button | ✅ | ❌ |

---

## Elements NOT Tested (Out of Scope)

| Element | Reason |
|---------|--------|
| File upload (drag & drop) | Requires file system access — excluded |
| Rich text editor | No editor found in current implementation |
| Modal dialogs | Appeared on delete/confirm actions not triggered |
| Toast notifications | Triggered by actions not fully automated |
| Infinite scroll | No content list had enough items |
| Date pickers | Not encountered in test flows |
| Assessment quiz questions | No assessment data seeded |
| Assignment submission form | No assignment data seeded |

---

## Element Discovery Methodology

The `discoverInteractiveElements()` helper in `e2e/utils/helpers.ts` discovers:

```typescript
const selectors = [
  'button:visible',
  'a:visible',
  'input:visible',
  'textarea:visible',
  'select:visible',
  '[role="button"]:visible',
  '[role="tab"]:visible',
  '[role="checkbox"]:visible',
  '[role="combobox"]:visible',
];
```

For each element, the helper captures: element type, text content / placeholder, and aria-label.

---

## Recommendations for Increased Coverage

1. **Seed content data** (DEF-008) — courses, learning paths, assessments, assignments. This unblocks ~40% of untested elements.
2. **Test tab interactions** — all tab-based pages (Assessments, Assignments, My-Learning, Mentor Assignments) have tab switching that should be explicitly tested.
3. **Test form submissions** — Admin create/edit flows are present but not triggered.
4. **Fix logout locator** (DEF-002) — allows logout workflow testing.
5. **Test modal dialogs** — confirm/delete modals exist but are not triggered in current tests.
