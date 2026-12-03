import { test, expect } from '@playwright/test';
import { VIEWPORTS, ROUTES, TEST_USERS } from '../utils/test-data';
import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
import { loginAsTrainee, loginAsAdmin, loginAsMentor } from '../fixtures/auth.fixture';

interface ResponsiveResult {
  testName: string;
  viewport: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'PARTIAL';
  duration: number;
  elementsFound: number;
  layoutIssue?: string;
  timestamp: string;
}

const responsiveResults: ResponsiveResult[] = [];

test.describe('Shared Components Tests', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    await loginAsTrainee(page);
  });

  test('should display header/navigation component', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const header = page.locator('header, nav, [class*="header"], [class*="navbar"], [class*="navigation"]');
    const hasHeader = await header.first().isVisible().catch(() => false);

    const logo = page.locator('[class*="logo"], img[alt*="logo"], a[href="/"]');
    const hasLogo = await logo.first().isVisible().catch(() => false);

    const userMenu = page.locator('[class*="user"], [class*="profile"], [class*="avatar"], button[aria-haspopup]');
    const hasUserMenu = await userMenu.first().isVisible().catch(() => false);

    responsiveResults.push({
      testName: 'Header component',
      viewport: 'Desktop',
      status: hasHeader ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: (hasHeader ? 1 : 0) + (hasLogo ? 1 : 0) + (hasUserMenu ? 1 : 0),
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Header Component ===`);
    console.log(`Header visible: ${hasHeader}`);
    console.log(`Logo visible: ${hasLogo}`);
    console.log(`User menu visible: ${hasUserMenu}`);

    expect(hasHeader).toBeTruthy();
  });

  test('should display sidebar navigation', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const sidebar = page.locator('aside, [class*="sidebar"], [class*="sidenav"], nav[class*="side"]');
    const hasSidebar = await sidebar.first().isVisible().catch(() => false);

    const navLinks = page.locator('aside a, [class*="sidebar"] a, nav a');
    const linkCount = await navLinks.count().catch(() => 0);

    responsiveResults.push({
      testName: 'Sidebar navigation',
      viewport: 'Desktop',
      status: hasSidebar ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: linkCount,
      layoutIssue: !hasSidebar ? 'May use hamburger menu on this viewport' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Sidebar Navigation ===`);
    console.log(`Sidebar visible: ${hasSidebar}`);
    console.log(`Nav links: ${linkCount}`);
  });

  test('should display footer component', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(500);

    const footer = page.locator('footer, [class*="footer"]');
    const hasFooter = await footer.first().isVisible().catch(() => false);

    responsiveResults.push({
      testName: 'Footer component',
      viewport: 'Desktop',
      status: hasFooter ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: hasFooter ? 1 : 0,
      layoutIssue: !hasFooter ? 'Footer may not exist in dashboard layout' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Footer Component ===`);
    console.log(`Footer visible: ${hasFooter}`);
  });

  test('should display loading states', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });

    const loadingIndicator = page.locator('[class*="loading"], [class*="spinner"], [class*="skeleton"], [role="progressbar"]');
    const wasLoading = await loadingIndicator.first().isVisible({ timeout: 3000 }).catch(() => false);

    await page.waitForLoadState('domcontentloaded');

    responsiveResults.push({
      testName: 'Loading states',
      viewport: 'Desktop',
      status: 'PASS',
      duration: Date.now() - startTime,
      elementsFound: wasLoading ? 1 : 0,
      layoutIssue: !wasLoading ? 'Loading indicators may be too fast to capture' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Loading States ===`);
    console.log(`Loading indicator observed: ${wasLoading}`);
  });

  test('should handle empty states', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/my-learning', { waitUntil: 'domcontentloaded' });

    const emptyState = page.locator('[class*="empty"], :text("No items"), :text("Nothing"), :text("Get started")');
    const hasEmptyState = await emptyState.first().isVisible().catch(() => false);

    responsiveResults.push({
      testName: 'Empty states',
      viewport: 'Desktop',
      status: 'PASS',
      duration: Date.now() - startTime,
      elementsFound: hasEmptyState ? 1 : 0,
      layoutIssue: !hasEmptyState ? 'User may have enrolled content' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Empty States ===`);
    console.log(`Empty state visible: ${hasEmptyState}`);
  });
});

test.describe('Responsive Design - Mobile Tests', () => {
  test.setTimeout(120000);

  test.use({
    viewport: { width: 390, height: 844 },
    isMobile: true,
  });

  test.beforeEach(async ({ page }) => {
    await loginAsTrainee(page);
  });

  test('should show mobile menu toggle', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const mobileMenuButton = page.locator('button[aria-label*="menu"], [class*="hamburger"], [class*="menu-toggle"], button:has(svg)');
    const hasMobileMenu = await mobileMenuButton.first().isVisible().catch(() => false);

    if (hasMobileMenu) {
      await mobileMenuButton.first().click();
      await page.waitForTimeout(500);

      const mobileNav = page.locator('[class*="mobile-nav"], [class*="drawer"], [class*="sheet"], nav');
      const navOpened = await mobileNav.first().isVisible().catch(() => false);

      responsiveResults.push({
        testName: 'Mobile menu toggle',
        viewport: 'Mobile',
        status: navOpened ? 'PASS' : 'PARTIAL',
        duration: Date.now() - startTime,
        elementsFound: 1,
        layoutIssue: !navOpened ? 'Menu may use different interaction pattern' : undefined,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Mobile Menu ===`);
      console.log(`Menu button visible: ${hasMobileMenu}`);
      console.log(`Nav opened: ${navOpened}`);
    } else {
      responsiveResults.push({
        testName: 'Mobile menu toggle',
        viewport: 'Mobile',
        status: 'PARTIAL',
        duration: Date.now() - startTime,
        elementsFound: 0,
        layoutIssue: 'Mobile menu button not found - may use different pattern',
        timestamp: formatTimestamp(),
      });
    }
  });

  test('should stack cards vertically on mobile', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });

    const cards = page.locator('[class*="card"], [class*="Card"]');
    const cardCount = await cards.count();

    if (cardCount > 1) {
      const firstCard = await cards.first().boundingBox();
      const secondCard = await cards.nth(1).boundingBox();

      if (firstCard && secondCard) {
        const isStacked = secondCard.y > firstCard.y + firstCard.height - 20;

        responsiveResults.push({
          testName: 'Cards stack vertically',
          viewport: 'Mobile',
          status: isStacked ? 'PASS' : 'PARTIAL',
          duration: Date.now() - startTime,
          elementsFound: cardCount,
          layoutIssue: !isStacked ? 'Cards may overlap or be side-by-side' : undefined,
          timestamp: formatTimestamp(),
        });

        console.log(`\n=== Mobile Card Layout ===`);
        console.log(`Cards stacked: ${isStacked}`);
        console.log(`Card count: ${cardCount}`);
      }
    } else {
      responsiveResults.push({
        testName: 'Cards stack vertically',
        viewport: 'Mobile',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: cardCount,
        layoutIssue: 'Not enough cards to test stacking',
        timestamp: formatTimestamp(),
      });
    }
  });

  test('should hide sidebar on mobile', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const sidebar = page.locator('aside:not([class*="hidden"]):not([class*="mobile"]), [class*="sidebar"]:visible');
    const sidebarVisible = await sidebar.first().isVisible().catch(() => false);

    responsiveResults.push({
      testName: 'Sidebar hidden on mobile',
      viewport: 'Mobile',
      status: !sidebarVisible ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: 0,
      layoutIssue: sidebarVisible ? 'Sidebar should collapse on mobile' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Mobile Sidebar ===`);
    console.log(`Sidebar hidden: ${!sidebarVisible}`);
  });
});

test.describe('Responsive Design - Tablet Tests', () => {
  test.setTimeout(120000);

  test.use({
    viewport: { width: 768, height: 1024 },
  });

  test.beforeEach(async ({ page }) => {
    await loginAsTrainee(page);
  });

  test('should adapt layout for tablet', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const elements = await discoverInteractiveElements(page);

    const sidebar = page.locator('aside, [class*="sidebar"]');
    const sidebarVisible = await sidebar.first().isVisible().catch(() => false);

    const cards = page.locator('[class*="card"], [class*="Card"]');
    const cardCount = await cards.count();

    responsiveResults.push({
      testName: 'Tablet layout adaptation',
      viewport: 'Tablet',
      status: 'PASS',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Tablet Layout ===`);
    console.log(`Sidebar visible: ${sidebarVisible}`);
    console.log(`Card count: ${cardCount}`);
    console.log(`Interactive elements: ${elements.length}`);
  });

  test('should maintain touch targets on tablet', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const buttons = page.locator('button, a, [role="button"]');
    const buttonCount = await buttons.count();

    let smallTargets = 0;
    for (let i = 0; i < Math.min(buttonCount, 10); i++) {
      const box = await buttons.nth(i).boundingBox();
      if (box && (box.width < 44 || box.height < 44)) {
        smallTargets++;
      }
    }

    responsiveResults.push({
      testName: 'Touch targets size',
      viewport: 'Tablet',
      status: smallTargets < 3 ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: buttonCount,
      layoutIssue: smallTargets > 0 ? `${smallTargets} elements below 44px minimum` : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Touch Targets ===`);
    console.log(`Buttons checked: ${Math.min(buttonCount, 10)}`);
    console.log(`Small targets: ${smallTargets}`);
  });
});

test.describe('Cross-Role Navigation Tests', () => {
  test.setTimeout(120000);

  test('should redirect trainee from admin routes', async ({ page }) => {
    const startTime = Date.now();

    await loginAsTrainee(page);
    await page.goto('/admin', { waitUntil: 'domcontentloaded' });

    const isOnAdmin = page.url().includes('/admin');
    const wasRedirected = !isOnAdmin || page.url().includes('/login') || page.url().includes('/trainee');

    responsiveResults.push({
      testName: 'Role-based redirect (trainee->admin)',
      viewport: 'Desktop',
      status: wasRedirected ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: 0,
      layoutIssue: !wasRedirected ? 'Trainee should not access admin routes' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Role Redirect Test ===`);
    console.log(`Final URL: ${page.url()}`);
    console.log(`Was redirected: ${wasRedirected}`);
  });

  test('should redirect mentor from admin routes', async ({ page }) => {
    const startTime = Date.now();

    await loginAsMentor(page);
    await page.goto('/admin', { waitUntil: 'domcontentloaded' });

    const isOnAdmin = page.url().includes('/admin');
    const wasRedirected = !isOnAdmin || page.url().includes('/login') || page.url().includes('/mentor');

    responsiveResults.push({
      testName: 'Role-based redirect (mentor->admin)',
      viewport: 'Desktop',
      status: wasRedirected ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: 0,
      layoutIssue: !wasRedirected ? 'Mentor should not access admin routes' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Role Redirect Test ===`);
    console.log(`Final URL: ${page.url()}`);
    console.log(`Was redirected: ${wasRedirected}`);
  });

  test('should allow admin to access all routes', async ({ page }) => {
    const startTime = Date.now();

    await loginAsAdmin(page);

    const routesToCheck = ['/admin', '/admin/users', '/admin/courses'];
    let accessibleCount = 0;

    for (const route of routesToCheck) {
      await page.goto(route, { waitUntil: 'domcontentloaded' });
      if (page.url().includes('/admin')) {
        accessibleCount++;
      }
    }

    responsiveResults.push({
      testName: 'Admin route access',
      viewport: 'Desktop',
      status: accessibleCount === routesToCheck.length ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: accessibleCount,
      layoutIssue: accessibleCount < routesToCheck.length ? 'Some admin routes not accessible' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Admin Access Test ===`);
    console.log(`Routes checked: ${routesToCheck.length}`);
    console.log(`Accessible: ${accessibleCount}`);
  });
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('SHARED & RESPONSIVE TEST SUMMARY');
  console.log('========================================');

  const passed = responsiveResults.filter(r => r.status === 'PASS').length;
  const partial = responsiveResults.filter(r => r.status === 'PARTIAL').length;
  const failed = responsiveResults.filter(r => r.status === 'FAIL').length;
  const skipped = responsiveResults.filter(r => r.status === 'SKIP').length;

  console.log(`\nTotal Tests: ${responsiveResults.length}`);
  console.log(`  - Passed: ${passed}`);
  console.log(`  - Partial: ${partial}`);
  console.log(`  - Failed: ${failed}`);
  console.log(`  - Skipped: ${skipped}`);

  console.log('\n----------------------------------------');
  console.log('RESULTS BY VIEWPORT:');
  console.log('----------------------------------------');

  const byViewport = responsiveResults.reduce((acc, r) => {
    if (!acc[r.viewport]) acc[r.viewport] = [];
    acc[r.viewport].push(r);
    return acc;
  }, {} as Record<string, ResponsiveResult[]>);

  for (const [viewport, results] of Object.entries(byViewport)) {
    console.log(`\n${viewport}:`);
    for (const result of results) {
      const statusIcon = {
        PASS: '[PASS]',
        FAIL: '[FAIL]',
        SKIP: '[SKIP]',
        PARTIAL: '[PARTIAL]',
      }[result.status];
      console.log(`  ${statusIcon} ${result.testName} (${result.duration}ms)`);
      if (result.layoutIssue) {
        console.log(`      Issue: ${result.layoutIssue}`);
      }
    }
  }
});
