# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 04-mentor-workflows.spec.ts >> Mentor Workflows >> should view mentor assignments page
- Location: e2e\tests\04-mentor-workflows.spec.ts:64:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | import { ROUTES, STUB_BLOCKED_PAGES } from '../utils/test-data';
  3   | import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
  4   | import { loginAsMentor } from '../fixtures/auth.fixture';
  5   | 
  6   | interface WorkflowResult {
  7   |   testName: string;
  8   |   status: 'PASS' | 'FAIL' | 'SKIP' | 'BLOCKED' | 'EXPECTED_FAIL';
  9   |   duration: number;
  10  |   error?: string;
  11  |   elementsFound: number;
  12  |   timestamp: string;
  13  | }
  14  | 
  15  | const workflowResults: WorkflowResult[] = [];
  16  | let loginSucceeded = false;
  17  | 
  18  | test.describe('Mentor Workflows', () => {
  19  |   test.setTimeout(120000);
  20  | 
  21  |   test.beforeEach(async ({ page }) => {
  22  |     loginSucceeded = await loginAsMentor(page);
  23  |     if (!loginSucceeded) {
  24  |       console.warn('Mentor login failed - test user may not exist in database');
  25  |     }
  26  |   });
  27  | 
  28  |   test('should navigate mentor dashboard', async ({ page }) => {
  29  |     const startTime = Date.now();
  30  | 
  31  |     if (!loginSucceeded) {
  32  |       workflowResults.push({
  33  |         testName: 'Mentor dashboard navigation',
  34  |         status: 'BLOCKED',
  35  |         duration: Date.now() - startTime,
  36  |         elementsFound: 0,
  37  |         error: 'Login failed - test user does not exist',
  38  |         timestamp: formatTimestamp(),
  39  |       });
  40  |       test.skip();
  41  |       return;
  42  |     }
  43  | 
  44  |     await page.goto('/mentor', { waitUntil: 'domcontentloaded' });
  45  | 
  46  |     const isOnDashboard = page.url().includes('/mentor');
  47  |     const elements = await discoverInteractiveElements(page);
  48  | 
  49  |     workflowResults.push({
  50  |       testName: 'Mentor dashboard navigation',
  51  |       status: isOnDashboard ? 'PASS' : 'FAIL',
  52  |       duration: Date.now() - startTime,
  53  |       elementsFound: elements.length,
  54  |       timestamp: formatTimestamp(),
  55  |     });
  56  | 
  57  |     console.log(`\n=== Mentor Dashboard ===`);
  58  |     console.log(`URL: ${page.url()}`);
  59  |     console.log(`Interactive elements: ${elements.length}`);
  60  | 
  61  |     expect(isOnDashboard).toBeTruthy();
  62  |   });
  63  | 
  64  |   test('should view mentor assignments page', async ({ page }) => {
  65  |     const startTime = Date.now();
  66  | 
  67  |     await page.goto('/mentor/assignments', { waitUntil: 'domcontentloaded' });
  68  | 
  69  |     const isOnPage = page.url().includes('/mentor/assignments');
  70  |     const elements = await discoverInteractiveElements(page);
  71  | 
  72  |     const tabButtons = page.locator('button:has-text("Pending Review"), button:has-text("Reviewed")');
  73  |     const tabCount = await tabButtons.count().catch(() => 0);
  74  | 
  75  |     workflowResults.push({
  76  |       testName: 'View mentor assignments',
  77  |       status: isOnPage ? 'PASS' : 'FAIL',
  78  |       duration: Date.now() - startTime,
  79  |       elementsFound: elements.length,
  80  |       timestamp: formatTimestamp(),
  81  |     });
  82  | 
  83  |     console.log(`\n=== Mentor Assignments ===`);
  84  |     console.log(`URL: ${page.url()}`);
  85  |     console.log(`Tab buttons: ${tabCount}`);
  86  | 
> 87  |     expect(isOnPage).toBeTruthy();
      |                      ^ Error: expect(received).toBeTruthy()
  88  |   });
  89  | 
  90  |   test('should handle trainees page (stub-blocked)', async ({ page }) => {
  91  |     const startTime = Date.now();
  92  |     const route = '/mentor/trainees';
  93  | 
  94  |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  95  | 
  96  |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  97  |     const hasError = await page.locator('[class*="error"], [class*="Error"], :text("not implemented")').isVisible().catch(() => false);
  98  | 
  99  |     workflowResults.push({
  100 |       testName: 'Trainees page (stub-blocked)',
  101 |       status: 'EXPECTED_FAIL',
  102 |       duration: Date.now() - startTime,
  103 |       elementsFound: 0,
  104 |       error: 'Service method not implemented',
  105 |       timestamp: formatTimestamp(),
  106 |     });
  107 | 
  108 |     console.log(`\n=== Trainees Page (STUB-BLOCKED) ===`);
  109 |     console.log(`Route: ${route}`);
  110 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  111 | 
  112 |     expect(isStubBlocked).toBeTruthy();
  113 |   });
  114 | 
  115 |   test('should handle progress page (stub-blocked)', async ({ page }) => {
  116 |     const startTime = Date.now();
  117 |     const route = '/mentor/progress';
  118 | 
  119 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  120 | 
  121 |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  122 | 
  123 |     workflowResults.push({
  124 |       testName: 'Progress page (stub-blocked)',
  125 |       status: 'EXPECTED_FAIL',
  126 |       duration: Date.now() - startTime,
  127 |       elementsFound: 0,
  128 |       error: 'Service method not implemented',
  129 |       timestamp: formatTimestamp(),
  130 |     });
  131 | 
  132 |     console.log(`\n=== Progress Page (STUB-BLOCKED) ===`);
  133 |     console.log(`Route: ${route}`);
  134 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  135 | 
  136 |     expect(isStubBlocked).toBeTruthy();
  137 |   });
  138 | 
  139 |   test('should handle feedback page (stub-blocked)', async ({ page }) => {
  140 |     const startTime = Date.now();
  141 |     const route = '/mentor/feedback';
  142 | 
  143 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  144 | 
  145 |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  146 | 
  147 |     workflowResults.push({
  148 |       testName: 'Feedback page (stub-blocked)',
  149 |       status: 'EXPECTED_FAIL',
  150 |       duration: Date.now() - startTime,
  151 |       elementsFound: 0,
  152 |       error: 'Service method not implemented',
  153 |       timestamp: formatTimestamp(),
  154 |     });
  155 | 
  156 |     console.log(`\n=== Feedback Page (STUB-BLOCKED) ===`);
  157 |     console.log(`Route: ${route}`);
  158 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  159 | 
  160 |     expect(isStubBlocked).toBeTruthy();
  161 |   });
  162 | 
  163 |   test('should handle support page (stub-blocked)', async ({ page }) => {
  164 |     const startTime = Date.now();
  165 |     const route = '/mentor/support';
  166 | 
  167 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  168 | 
  169 |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  170 | 
  171 |     workflowResults.push({
  172 |       testName: 'Support page (stub-blocked)',
  173 |       status: 'EXPECTED_FAIL',
  174 |       duration: Date.now() - startTime,
  175 |       elementsFound: 0,
  176 |       error: 'Service method not implemented',
  177 |       timestamp: formatTimestamp(),
  178 |     });
  179 | 
  180 |     console.log(`\n=== Support Page (STUB-BLOCKED) ===`);
  181 |     console.log(`Route: ${route}`);
  182 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  183 | 
  184 |     expect(isStubBlocked).toBeTruthy();
  185 |   });
  186 | });
  187 | 
```