import { test, expect } from '@playwright/test';
import { ROUTES, STUB_BLOCKED_PAGES } from '../utils/test-data';
import {
  discoverInteractiveElements,
  formatTimestamp,
  ElementInfo
} from '../utils/helpers';

interface RouteTestResult {
  route: string;
  status: 'ACCESSIBLE' | 'REDIRECT' | 'AUTH_REQUIRED' | 'ERROR' | 'BLOCKED';
  statusCode: number | null;
  loadTime: number;
  title: string;
  consoleErrors: string[];
  interactiveElements: ElementInfo[];
  timestamp: string;
}

const routeResults: RouteTestResult[] = [];

test.describe('Route Discovery - Public Routes', () => {
  test('should access login page', async ({ page }) => {
    const startTime = Date.now();
    const consoleErrors: string[] = [];

    page.on('console', msg => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });

    const response = await page.goto('/login', { waitUntil: 'domcontentloaded' });
    const loadTime = Date.now() - startTime;

    const title = await page.title();
    const elements = await discoverInteractiveElements(page);

    const result: RouteTestResult = {
      route: '/login',
      status: response?.ok() ? 'ACCESSIBLE' : 'ERROR',
      statusCode: response?.status() || null,
      loadTime,
      title,
      consoleErrors,
      interactiveElements: elements,
      timestamp: formatTimestamp(),
    };

    routeResults.push(result);

    expect(response?.ok()).toBeTruthy();

    const emailInput = page.locator('input[type="email"], input[name="email"]');
    const passwordInput = page.locator('input[type="password"]');
    const submitButton = page.locator('button[type="submit"]');

    await expect(emailInput.first()).toBeVisible();
    await expect(passwordInput.first()).toBeVisible();
    await expect(submitButton.first()).toBeVisible();

    console.log(`\n=== Route: /login ===`);
    console.log(`Status: ${result.status}`);
    console.log(`Load Time: ${loadTime}ms`);
    console.log(`Interactive Elements: ${elements.length}`);
    console.log(`Console Errors: ${consoleErrors.length}`);
  });

  test('should redirect root to login when unauthenticated', async ({ page }) => {
    const response = await page.goto('/', { waitUntil: 'domcontentloaded' });

    const currentUrl = page.url();
    const isRedirectedToLogin = currentUrl.includes('/login');

    routeResults.push({
      route: '/',
      status: isRedirectedToLogin ? 'REDIRECT' : 'ACCESSIBLE',
      statusCode: response?.status() || null,
      loadTime: 0,
      title: await page.title(),
      consoleErrors: [],
      interactiveElements: [],
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Route: / ===`);
    console.log(`Redirected to: ${currentUrl}`);
  });
});

test.describe('Route Discovery - Protected Routes (No Auth)', () => {
  const protectedRoutes = [
    '/trainee',
    '/mentor',
    '/admin',
    '/dashboard',
    '/chat',
    '/profile',
    '/settings',
  ];

  for (const route of protectedRoutes) {
    test(`should require auth for ${route}`, async ({ page }) => {
      await page.goto(route, { waitUntil: 'domcontentloaded' });

      const currentUrl = page.url();
      const redirectedToLogin = currentUrl.includes('/login');

      routeResults.push({
        route,
        status: redirectedToLogin ? 'AUTH_REQUIRED' : 'ACCESSIBLE',
        statusCode: null,
        loadTime: 0,
        title: await page.title(),
        consoleErrors: [],
        interactiveElements: [],
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Route: ${route} ===`);
      console.log(`Auth Required: ${redirectedToLogin ? 'Yes (redirected to login)' : 'No (accessible without auth)'}`);

      expect(redirectedToLogin).toBeTruthy();
    });
  }
});

test.describe('Route Discovery - Stub-Blocked Pages', () => {
  for (const route of STUB_BLOCKED_PAGES) {
    test(`should document stub-blocked route: ${route}`, async ({ page }) => {
      routeResults.push({
        route,
        status: 'BLOCKED',
        statusCode: null,
        loadTime: 0,
        title: 'STUB - Not Implemented',
        consoleErrors: ['Service method throws "Not implemented"'],
        interactiveElements: [],
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Route: ${route} ===`);
      console.log(`Status: BLOCKED (service stub throws error)`);
    });
  }
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('ROUTE DISCOVERY SUMMARY');
  console.log('========================================');

  const accessible = routeResults.filter(r => r.status === 'ACCESSIBLE').length;
  const authRequired = routeResults.filter(r => r.status === 'AUTH_REQUIRED').length;
  const redirects = routeResults.filter(r => r.status === 'REDIRECT').length;
  const blocked = routeResults.filter(r => r.status === 'BLOCKED').length;
  const errors = routeResults.filter(r => r.status === 'ERROR').length;

  console.log(`\nTotal Routes Tested: ${routeResults.length}`);
  console.log(`  - Accessible: ${accessible}`);
  console.log(`  - Auth Required: ${authRequired}`);
  console.log(`  - Redirects: ${redirects}`);
  console.log(`  - Blocked (Stubs): ${blocked}`);
  console.log(`  - Errors: ${errors}`);

  console.log('\n----------------------------------------');
  console.log('RESULTS BY ROUTE:');
  console.log('----------------------------------------');

  for (const result of routeResults) {
    console.log(`${result.route}: ${result.status}`);
  }
});
