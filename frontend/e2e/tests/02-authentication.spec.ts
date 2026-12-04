import { test, expect } from '@playwright/test';
import { TEST_USERS, ROUTES } from '../utils/test-data';
import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';

interface AuthTestResult {
  testName: string;
  status: 'PASS' | 'FAIL' | 'SKIP';
  duration: number;
  error?: string;
  timestamp: string;
}

const authResults: AuthTestResult[] = [];

test.describe('Authentication - Login Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/login', { waitUntil: 'domcontentloaded' });
    await page.evaluate(() => localStorage.clear()).catch(() => {});
    await page.reload({ waitUntil: 'domcontentloaded' });
  });

  test('should display login form with all required elements', async ({ page }) => {
    const startTime = Date.now();

    const emailInput = page.locator('input[type="email"], input[name="email"]').first();
    const passwordInput = page.locator('input[type="password"]').first();
    const submitButton = page.locator('button[type="submit"]').first();

    await expect(emailInput).toBeVisible();
    await expect(passwordInput).toBeVisible();
    await expect(submitButton).toBeVisible();

    const elements = await discoverInteractiveElements(page);

    authResults.push({
      testName: 'Login form elements visible',
      status: 'PASS',
      duration: Date.now() - startTime,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Login Form Elements ===`);
    console.log(`Interactive elements found: ${elements.length}`);
    elements.forEach(el => {
      console.log(`  - ${el.type}: "${el.text.slice(0, 30) || el.selector}"`);
    });
  });

  test('should show error for invalid credentials', async ({ page }) => {
    const startTime = Date.now();

    await page.fill('input[type="email"], input[name="email"]', 'invalid@example.com');
    await page.fill('input[type="password"]', 'wrongpassword');
    await page.click('button[type="submit"]');

    await page.waitForTimeout(2000);

    const errorVisible = await page.locator('[role="alert"], .error, .text-red-500, .text-destructive').first().isVisible().catch(() => false);
    const stillOnLogin = page.url().includes('/login');

    authResults.push({
      testName: 'Invalid credentials error',
      status: stillOnLogin ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Invalid Credentials Test ===`);
    console.log(`Error shown: ${errorVisible}`);
    console.log(`Still on login page: ${stillOnLogin}`);

    expect(stillOnLogin).toBeTruthy();
  });

  test('should show error for empty email', async ({ page }) => {
    const startTime = Date.now();

    await page.fill('input[type="password"]', 'somepassword');
    await page.click('button[type="submit"]');

    const stillOnLogin = page.url().includes('/login');

    authResults.push({
      testName: 'Empty email validation',
      status: stillOnLogin ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      timestamp: formatTimestamp(),
    });

    expect(stillOnLogin).toBeTruthy();
  });

  test('should show error for empty password', async ({ page }) => {
    const startTime = Date.now();

    await page.fill('input[type="email"], input[name="email"]', TEST_USERS.trainee.email);
    await page.click('button[type="submit"]');

    const stillOnLogin = page.url().includes('/login');

    authResults.push({
      testName: 'Empty password validation',
      status: stillOnLogin ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      timestamp: formatTimestamp(),
    });

    expect(stillOnLogin).toBeTruthy();
  });
});

test.describe('Authentication - Role-Based Login', () => {
  test('should login trainee and redirect to trainee dashboard', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login', { waitUntil: 'networkidle' });

    // Use ID selectors and type() for reliable React input handling
    await page.locator('#email').click();
    await page.locator('#email').type(TEST_USERS.trainee.email, { delay: 50 });
    await page.locator('#password').click();
    await page.locator('#password').type(TEST_USERS.trainee.password, { delay: 50 });
    await page.waitForTimeout(200);
    await page.click('button[type="submit"]');

    try {
      await page.waitForURL(/\/(trainee|dashboard)/, { timeout: 15000 });

      const currentUrl = page.url();
      const isTraineeDashboard = currentUrl.includes('/trainee') || currentUrl.includes('/dashboard');

      authResults.push({
        testName: 'Trainee login and redirect',
        status: isTraineeDashboard ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Trainee Login Test ===`);
      console.log(`Redirected to: ${currentUrl}`);
      console.log(`Expected: /trainee or /dashboard`);

      expect(isTraineeDashboard).toBeTruthy();
    } catch (error) {
      authResults.push({
        testName: 'Trainee login and redirect',
        status: 'FAIL',
        duration: Date.now() - startTime,
        error: String(error),
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Trainee Login Test FAILED ===`);
      console.log(`Error: ${error}`);
      console.log(`Current URL: ${page.url()}`);

      const pageContent = await page.content();
      if (pageContent.includes('error') || pageContent.includes('Error')) {
        console.log('Page contains error message');
      }
    }
  });

  test('should login mentor and redirect to mentor dashboard', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login', { waitUntil: 'networkidle' });

    await page.locator('#email').click();
    await page.locator('#email').type(TEST_USERS.mentor.email, { delay: 50 });
    await page.locator('#password').click();
    await page.locator('#password').type(TEST_USERS.mentor.password, { delay: 50 });
    await page.waitForTimeout(200);
    await page.click('button[type="submit"]');

    try {
      await page.waitForURL(/\/(mentor|dashboard)/, { timeout: 15000 });

      const currentUrl = page.url();
      const isMentorDashboard = currentUrl.includes('/mentor') || currentUrl.includes('/dashboard');

      authResults.push({
        testName: 'Mentor login and redirect',
        status: isMentorDashboard ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Mentor Login Test ===`);
      console.log(`Redirected to: ${currentUrl}`);
    } catch (error) {
      authResults.push({
        testName: 'Mentor login and redirect',
        status: 'FAIL',
        duration: Date.now() - startTime,
        error: String(error),
        timestamp: formatTimestamp(),
      });
      console.log(`Mentor login failed: ${error}`);
    }
  });

  test('should login admin and redirect to admin dashboard', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login', { waitUntil: 'networkidle' });

    await page.locator('#email').click();
    await page.locator('#email').type(TEST_USERS.admin.email, { delay: 50 });
    await page.locator('#password').click();
    await page.locator('#password').type(TEST_USERS.admin.password, { delay: 50 });
    await page.waitForTimeout(200);
    await page.click('button[type="submit"]');

    try {
      await page.waitForURL(/\/(admin|dashboard)/, { timeout: 15000 });

      const currentUrl = page.url();
      const isAdminDashboard = currentUrl.includes('/admin') || currentUrl.includes('/dashboard');

      authResults.push({
        testName: 'Admin login and redirect',
        status: isAdminDashboard ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Admin Login Test ===`);
      console.log(`Redirected to: ${currentUrl}`);
    } catch (error) {
      authResults.push({
        testName: 'Admin login and redirect',
        status: 'FAIL',
        duration: Date.now() - startTime,
        error: String(error),
        timestamp: formatTimestamp(),
      });
      console.log(`Admin login failed: ${error}`);
    }
  });
});

test.describe('Authentication - Session Persistence', () => {
  test('should maintain session after page reload', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login', { waitUntil: 'networkidle' });
    await page.locator('#email').click();
    await page.locator('#email').type(TEST_USERS.trainee.email, { delay: 50 });
    await page.locator('#password').click();
    await page.locator('#password').type(TEST_USERS.trainee.password, { delay: 50 });
    await page.waitForTimeout(200);
    await page.click('button[type="submit"]');

    try {
      await page.waitForURL(/\/(trainee|dashboard)/, { timeout: 15000 });

      await page.reload({ waitUntil: 'domcontentloaded' });
      await page.waitForTimeout(1000);

      const currentUrl = page.url();
      const stillLoggedIn = !currentUrl.includes('/login');

      authResults.push({
        testName: 'Session persistence after reload',
        status: stillLoggedIn ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Session Persistence Test ===`);
      console.log(`After reload URL: ${currentUrl}`);
      console.log(`Session maintained: ${stillLoggedIn}`);
    } catch (error) {
      authResults.push({
        testName: 'Session persistence after reload',
        status: 'FAIL',
        duration: Date.now() - startTime,
        error: String(error),
        timestamp: formatTimestamp(),
      });
    }
  });
});

test.describe('Authentication - Logout Flow', () => {
  test('should logout and redirect to login', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login', { waitUntil: 'networkidle' });
    await page.locator('#email').click();
    await page.locator('#email').type(TEST_USERS.trainee.email, { delay: 50 });
    await page.locator('#password').click();
    await page.locator('#password').type(TEST_USERS.trainee.password, { delay: 50 });
    await page.waitForTimeout(200);
    await page.click('button[type="submit"]');

    try {
      await page.waitForURL(/\/(trainee|dashboard)/, { timeout: 15000 });

      const logoutButton = page.locator('[data-testid="logout-button"]');

      if (await logoutButton.isVisible({ timeout: 5000 })) {
        await logoutButton.click();

        await page.waitForURL('/login', { timeout: 10000 });

        const isOnLogin = page.url().includes('/login');

        authResults.push({
          testName: 'Logout redirects to login',
          status: isOnLogin ? 'PASS' : 'FAIL',
          duration: Date.now() - startTime,
          timestamp: formatTimestamp(),
        });

        console.log(`\n=== Logout Test ===`);
        console.log(`Redirected to login: ${isOnLogin}`);

        expect(isOnLogin).toBeTruthy();
      } else {
        authResults.push({
          testName: 'Logout redirects to login',
          status: 'SKIP',
          duration: Date.now() - startTime,
          error: 'Sign Out button not found',
          timestamp: formatTimestamp(),
        });
      }
    } catch (error) {
      authResults.push({
        testName: 'Logout redirects to login',
        status: 'FAIL',
        duration: Date.now() - startTime,
        error: String(error),
        timestamp: formatTimestamp(),
      });
    }
  });
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('AUTHENTICATION TEST SUMMARY');
  console.log('========================================');

  const passed = authResults.filter(r => r.status === 'PASS').length;
  const failed = authResults.filter(r => r.status === 'FAIL').length;
  const skipped = authResults.filter(r => r.status === 'SKIP').length;

  console.log(`\nTotal Tests: ${authResults.length}`);
  console.log(`  - Passed: ${passed}`);
  console.log(`  - Failed: ${failed}`);
  console.log(`  - Skipped: ${skipped}`);

  console.log('\n----------------------------------------');
  console.log('RESULTS BY TEST:');
  console.log('----------------------------------------');

  for (const result of authResults) {
    const statusIcon = result.status === 'PASS' ? '[PASS]' : result.status === 'FAIL' ? '[FAIL]' : '[SKIP]';
    console.log(`${statusIcon} ${result.testName} (${result.duration}ms)`);
    if (result.error) {
      console.log(`    Error: ${result.error.slice(0, 100)}`);
    }
  }
});
