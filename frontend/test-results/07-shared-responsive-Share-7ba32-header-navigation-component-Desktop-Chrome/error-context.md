# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 07-shared-responsive.spec.ts >> Shared Components Tests >> should display header/navigation component
- Location: e2e\tests\07-shared-responsive.spec.ts:25:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | import { VIEWPORTS, ROUTES, TEST_USERS } from '../utils/test-data';
  3   | import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
  4   | import { loginAsTrainee, loginAsAdmin, loginAsMentor } from '../fixtures/auth.fixture';
  5   | 
  6   | interface ResponsiveResult {
  7   |   testName: string;
  8   |   viewport: string;
  9   |   status: 'PASS' | 'FAIL' | 'SKIP' | 'PARTIAL';
  10  |   duration: number;
  11  |   elementsFound: number;
  12  |   layoutIssue?: string;
  13  |   timestamp: string;
  14  | }
  15  | 
  16  | const responsiveResults: ResponsiveResult[] = [];
  17  | 
  18  | test.describe('Shared Components Tests', () => {
  19  |   test.setTimeout(120000);
  20  | 
  21  |   test.beforeEach(async ({ page }) => {
  22  |     await loginAsTrainee(page);
  23  |   });
  24  | 
  25  |   test('should display header/navigation component', async ({ page }) => {
  26  |     const startTime = Date.now();
  27  | 
  28  |     await page.goto('/trainee', { waitUntil: 'domcontentloaded' });
  29  | 
  30  |     const header = page.locator('header, nav, [class*="header"], [class*="navbar"], [class*="navigation"]');
  31  |     const hasHeader = await header.first().isVisible().catch(() => false);
  32  | 
  33  |     const logo = page.locator('[class*="logo"], img[alt*="logo"], a[href="/"]');
  34  |     const hasLogo = await logo.first().isVisible().catch(() => false);
  35  | 
  36  |     const userMenu = page.locator('[class*="user"], [class*="profile"], [class*="avatar"], button[aria-haspopup]');
  37  |     const hasUserMenu = await userMenu.first().isVisible().catch(() => false);
  38  | 
  39  |     responsiveResults.push({
  40  |       testName: 'Header component',
  41  |       viewport: 'Desktop',
  42  |       status: hasHeader ? 'PASS' : 'FAIL',
  43  |       duration: Date.now() - startTime,
  44  |       elementsFound: (hasHeader ? 1 : 0) + (hasLogo ? 1 : 0) + (hasUserMenu ? 1 : 0),
  45  |       timestamp: formatTimestamp(),
  46  |     });
  47  | 
  48  |     console.log(`\n=== Header Component ===`);
  49  |     console.log(`Header visible: ${hasHeader}`);
  50  |     console.log(`Logo visible: ${hasLogo}`);
  51  |     console.log(`User menu visible: ${hasUserMenu}`);
  52  | 
> 53  |     expect(hasHeader).toBeTruthy();
      |                       ^ Error: expect(received).toBeTruthy()
  54  |   });
  55  | 
  56  |   test('should display sidebar navigation', async ({ page }) => {
  57  |     const startTime = Date.now();
  58  | 
  59  |     await page.goto('/trainee', { waitUntil: 'domcontentloaded' });
  60  | 
  61  |     const sidebar = page.locator('aside, [class*="sidebar"], [class*="sidenav"], nav[class*="side"]');
  62  |     const hasSidebar = await sidebar.first().isVisible().catch(() => false);
  63  | 
  64  |     const navLinks = page.locator('aside a, [class*="sidebar"] a, nav a');
  65  |     const linkCount = await navLinks.count().catch(() => 0);
  66  | 
  67  |     responsiveResults.push({
  68  |       testName: 'Sidebar navigation',
  69  |       viewport: 'Desktop',
  70  |       status: hasSidebar ? 'PASS' : 'PARTIAL',
  71  |       duration: Date.now() - startTime,
  72  |       elementsFound: linkCount,
  73  |       layoutIssue: !hasSidebar ? 'May use hamburger menu on this viewport' : undefined,
  74  |       timestamp: formatTimestamp(),
  75  |     });
  76  | 
  77  |     console.log(`\n=== Sidebar Navigation ===`);
  78  |     console.log(`Sidebar visible: ${hasSidebar}`);
  79  |     console.log(`Nav links: ${linkCount}`);
  80  |   });
  81  | 
  82  |   test('should display footer component', async ({ page }) => {
  83  |     const startTime = Date.now();
  84  | 
  85  |     await page.goto('/trainee', { waitUntil: 'domcontentloaded' });
  86  | 
  87  |     await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  88  |     await page.waitForTimeout(500);
  89  | 
  90  |     const footer = page.locator('footer, [class*="footer"]');
  91  |     const hasFooter = await footer.first().isVisible().catch(() => false);
  92  | 
  93  |     responsiveResults.push({
  94  |       testName: 'Footer component',
  95  |       viewport: 'Desktop',
  96  |       status: hasFooter ? 'PASS' : 'PARTIAL',
  97  |       duration: Date.now() - startTime,
  98  |       elementsFound: hasFooter ? 1 : 0,
  99  |       layoutIssue: !hasFooter ? 'Footer may not exist in dashboard layout' : undefined,
  100 |       timestamp: formatTimestamp(),
  101 |     });
  102 | 
  103 |     console.log(`\n=== Footer Component ===`);
  104 |     console.log(`Footer visible: ${hasFooter}`);
  105 |   });
  106 | 
  107 |   test('should display loading states', async ({ page }) => {
  108 |     const startTime = Date.now();
  109 | 
  110 |     await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });
  111 | 
  112 |     const loadingIndicator = page.locator('[class*="loading"], [class*="spinner"], [class*="skeleton"], [role="progressbar"]');
  113 |     const wasLoading = await loadingIndicator.first().isVisible({ timeout: 3000 }).catch(() => false);
  114 | 
  115 |     await page.waitForLoadState('domcontentloaded');
  116 | 
  117 |     responsiveResults.push({
  118 |       testName: 'Loading states',
  119 |       viewport: 'Desktop',
  120 |       status: 'PASS',
  121 |       duration: Date.now() - startTime,
  122 |       elementsFound: wasLoading ? 1 : 0,
  123 |       layoutIssue: !wasLoading ? 'Loading indicators may be too fast to capture' : undefined,
  124 |       timestamp: formatTimestamp(),
  125 |     });
  126 | 
  127 |     console.log(`\n=== Loading States ===`);
  128 |     console.log(`Loading indicator observed: ${wasLoading}`);
  129 |   });
  130 | 
  131 |   test('should handle empty states', async ({ page }) => {
  132 |     const startTime = Date.now();
  133 | 
  134 |     await page.goto('/trainee/my-learning', { waitUntil: 'domcontentloaded' });
  135 | 
  136 |     const emptyState = page.locator('[class*="empty"], :text("No items"), :text("Nothing"), :text("Get started")');
  137 |     const hasEmptyState = await emptyState.first().isVisible().catch(() => false);
  138 | 
  139 |     responsiveResults.push({
  140 |       testName: 'Empty states',
  141 |       viewport: 'Desktop',
  142 |       status: 'PASS',
  143 |       duration: Date.now() - startTime,
  144 |       elementsFound: hasEmptyState ? 1 : 0,
  145 |       layoutIssue: !hasEmptyState ? 'User may have enrolled content' : undefined,
  146 |       timestamp: formatTimestamp(),
  147 |     });
  148 | 
  149 |     console.log(`\n=== Empty States ===`);
  150 |     console.log(`Empty state visible: ${hasEmptyState}`);
  151 |   });
  152 | });
  153 | 
```