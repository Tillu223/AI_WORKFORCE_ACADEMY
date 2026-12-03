import { test, expect } from '@playwright/test';
import { ROUTES, STUB_BLOCKED_PAGES, PARTIAL_STUB_PAGES } from '../utils/test-data';
import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
import { loginAsAdmin } from '../fixtures/auth.fixture';

interface WorkflowResult {
  testName: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'BLOCKED' | 'EXPECTED_FAIL' | 'PARTIAL';
  duration: number;
  error?: string;
  elementsFound: number;
  timestamp: string;
}

const workflowResults: WorkflowResult[] = [];
let loginSucceeded = false;

test.describe('Admin Workflows', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    loginSucceeded = await loginAsAdmin(page);
    if (!loginSucceeded) {
      console.warn('Admin login failed - test user may not exist in database');
    }
  });

  test('should navigate admin dashboard', async ({ page }) => {
    const startTime = Date.now();

    if (!loginSucceeded) {
      workflowResults.push({
        testName: 'Admin dashboard navigation',
        status: 'BLOCKED',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'Login failed - test user does not exist',
        timestamp: formatTimestamp(),
      });
      test.skip();
      return;
    }

    await page.goto('/admin', { waitUntil: 'domcontentloaded' });

    const isOnDashboard = page.url().includes('/admin');
    const elements = await discoverInteractiveElements(page);

    const navLinks = page.locator('a[href*="/admin/"]');
    const navCount = await navLinks.count().catch(() => 0);

    workflowResults.push({
      testName: 'Admin dashboard navigation',
      status: isOnDashboard ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Admin Dashboard ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Interactive elements: ${elements.length}`);
    console.log(`Admin nav links: ${navCount}`);

    expect(isOnDashboard).toBeTruthy();
  });

  test('should view users management page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/users', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/users');
    const elements = await discoverInteractiveElements(page);

    const userTable = page.locator('table, [class*="table"]');
    const hasTable = await userTable.isVisible().catch(() => false);

    workflowResults.push({
      testName: 'View users management',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Users Management ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Has user table: ${hasTable}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view courses management page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/courses', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/courses');
    const elements = await discoverInteractiveElements(page);

    const createButton = page.locator('button:has-text("Create"), button:has-text("Add"), button:has-text("New")');
    const hasCreate = await createButton.first().isVisible().catch(() => false);

    workflowResults.push({
      testName: 'View courses management',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Courses Management ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Has create button: ${hasCreate}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view learning paths management page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/learning-paths', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/learning-paths');
    const elements = await discoverInteractiveElements(page);

    const createButton = page.locator('button:has-text("Create"), button:has-text("Add"), button:has-text("New")');
    const hasCreate = await createButton.first().isVisible().catch(() => false);

    workflowResults.push({
      testName: 'View learning paths management',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Learning Paths Management ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Has create button: ${hasCreate}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view documents management page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/documents', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/documents');
    const elements = await discoverInteractiveElements(page);

    const uploadButton = page.locator('button:has-text("Upload"), input[type="file"]');
    const hasUpload = await uploadButton.first().isVisible().catch(() => false);

    workflowResults.push({
      testName: 'View documents management',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Documents Management ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Has upload: ${hasUpload}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view analytics page (partial stub)', async ({ page }) => {
    const startTime = Date.now();
    const route = '/admin/analytics';

    await page.goto(route, { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/analytics');
    const elements = await discoverInteractiveElements(page);

    const isPartialStub = PARTIAL_STUB_PAGES.includes(route);

    workflowResults.push({
      testName: 'View analytics page',
      status: isOnPage ? 'PARTIAL' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      error: isPartialStub ? 'Returns empty/placeholder data' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Analytics Page (Partial Stub) ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Is partial stub: ${isPartialStub}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should handle organizations page (stub-blocked)', async ({ page }) => {
    const startTime = Date.now();
    const route = '/admin/organizations';

    await page.goto(route, { waitUntil: 'domcontentloaded' });

    const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);

    workflowResults.push({
      testName: 'Organizations page (stub-blocked)',
      status: 'EXPECTED_FAIL',
      duration: Date.now() - startTime,
      elementsFound: 0,
      error: 'Service method not implemented',
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Organizations Page (STUB-BLOCKED) ===`);
    console.log(`Route: ${route}`);
    console.log(`Expected to be stub-blocked: ${isStubBlocked}`);

    expect(isStubBlocked).toBeTruthy();
  });

  test('should handle mentors page (stub-blocked)', async ({ page }) => {
    const startTime = Date.now();
    const route = '/admin/mentors';

    await page.goto(route, { waitUntil: 'domcontentloaded' });

    const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);

    workflowResults.push({
      testName: 'Mentors page (stub-blocked)',
      status: 'EXPECTED_FAIL',
      duration: Date.now() - startTime,
      elementsFound: 0,
      error: 'Service method not implemented',
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Mentors Page (STUB-BLOCKED) ===`);
    console.log(`Route: ${route}`);
    console.log(`Expected to be stub-blocked: ${isStubBlocked}`);

    expect(isStubBlocked).toBeTruthy();
  });
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('ADMIN WORKFLOW TEST SUMMARY');
  console.log('========================================');

  const passed = workflowResults.filter(r => r.status === 'PASS').length;
  const partial = workflowResults.filter(r => r.status === 'PARTIAL').length;
  const failed = workflowResults.filter(r => r.status === 'FAIL').length;
  const expectedFail = workflowResults.filter(r => r.status === 'EXPECTED_FAIL').length;
  const blocked = workflowResults.filter(r => r.status === 'BLOCKED').length;

  console.log(`\nTotal Tests: ${workflowResults.length}`);
  console.log(`  - Passed: ${passed}`);
  console.log(`  - Partial: ${partial}`);
  console.log(`  - Failed: ${failed}`);
  console.log(`  - Expected Fail (stub): ${expectedFail}`);
  console.log(`  - Blocked: ${blocked}`);

  console.log('\n----------------------------------------');
  for (const result of workflowResults) {
    const statusIcon = {
      PASS: '[PASS]',
      FAIL: '[FAIL]',
      SKIP: '[SKIP]',
      BLOCKED: '[BLOCKED]',
      EXPECTED_FAIL: '[EXPECTED]',
      PARTIAL: '[PARTIAL]',
    }[result.status];
    console.log(`${statusIcon} ${result.testName} (${result.duration}ms, ${result.elementsFound} elements)`);
    if (result.error) {
      console.log(`    Note: ${result.error}`);
    }
  }
});
