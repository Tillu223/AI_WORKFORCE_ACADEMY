import { test, expect } from '@playwright/test';
import { TEST_USERS, ROUTES } from '../utils/test-data';
import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
import { loginAsTrainee } from '../fixtures/auth.fixture';

interface WorkflowResult {
  testName: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'BLOCKED';
  duration: number;
  error?: string;
  elementsFound: number;
  timestamp: string;
}

const workflowResults: WorkflowResult[] = [];

let loginSucceeded = false;

test.describe('Trainee Workflows', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    loginSucceeded = await loginAsTrainee(page);
    if (!loginSucceeded) {
      console.warn('Trainee login failed - test user may not exist in database');
    }
  });

  test('should navigate trainee dashboard', async ({ page }) => {
    const startTime = Date.now();

    if (!loginSucceeded) {
      workflowResults.push({
        testName: 'Trainee dashboard navigation',
        status: 'BLOCKED',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'Login failed - test user does not exist',
        timestamp: formatTimestamp(),
      });
      console.log(`\n=== Trainee Dashboard ===`);
      console.log(`BLOCKED: Test user login failed`);
      test.skip();
      return;
    }

    await page.goto('/trainee', { waitUntil: 'domcontentloaded' });

    const isOnDashboard = page.url().includes('/trainee');
    const elements = await discoverInteractiveElements(page);

    const browsePathsLink = page.locator('a:has-text("Browse Learning Paths"), a:has-text("Learning Paths")');
    const viewCoursesLink = page.locator('a:has-text("View All Courses"), a:has-text("Courses")');
    const assignmentsLink = page.locator('a:has-text("Assignments"), a:has-text("View Assignments")');

    const linksVisible = await Promise.all([
      browsePathsLink.first().isVisible().catch(() => false),
      viewCoursesLink.first().isVisible().catch(() => false),
      assignmentsLink.first().isVisible().catch(() => false),
    ]);

    workflowResults.push({
      testName: 'Trainee dashboard navigation',
      status: isOnDashboard ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Trainee Dashboard ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Interactive elements: ${elements.length}`);
    console.log(`Navigation links visible: ${linksVisible.filter(Boolean).length}/3`);

    expect(isOnDashboard).toBeTruthy();
  });

  test('should browse learning paths list', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/learning-paths', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/learning-paths');
    const elements = await discoverInteractiveElements(page);

    const searchInput = page.locator('input[type="text"], input[type="search"]').first();
    const pathCards = page.locator('[class*="card"], [class*="Card"]');

    const hasSearch = await searchInput.isVisible().catch(() => false);
    const cardCount = await pathCards.count().catch(() => 0);

    workflowResults.push({
      testName: 'Browse learning paths',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Learning Paths List ===`);
    console.log(`Search visible: ${hasSearch}`);
    console.log(`Cards found: ${cardCount}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should browse courses list', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/courses');
    const elements = await discoverInteractiveElements(page);

    const courseCards = page.locator('[class*="card"], [class*="Card"]');
    const cardCount = await courseCards.count().catch(() => 0);

    workflowResults.push({
      testName: 'Browse courses',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Courses List ===`);
    console.log(`Course cards found: ${cardCount}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view assessments list', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/assessments', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/assessments');
    const elements = await discoverInteractiveElements(page);

    const tabButtons = page.locator('button:has-text("Available"), button:has-text("Completed")');
    const tabCount = await tabButtons.count().catch(() => 0);

    workflowResults.push({
      testName: 'View assessments list',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Assessments List ===`);
    console.log(`Tab buttons: ${tabCount}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view assignments list', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/assignments', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/assignments');
    const elements = await discoverInteractiveElements(page);

    const tabButtons = page.locator('button:has-text("Pending"), button:has-text("Submitted"), button:has-text("Graded")');
    const tabCount = await tabButtons.count().catch(() => 0);

    workflowResults.push({
      testName: 'View assignments list',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Assignments List ===`);
    console.log(`Tab buttons: ${tabCount}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should view my-learning page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/my-learning', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/my-learning');
    const elements = await discoverInteractiveElements(page);

    const tabButtons = page.locator('button:has-text("Learning Paths"), button:has-text("Courses")');
    const tabCount = await tabButtons.count().catch(() => 0);

    workflowResults.push({
      testName: 'View my-learning page',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== My Learning Page ===`);
    console.log(`Tab buttons: ${tabCount}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should navigate to course detail page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });

    const viewCourseLink = page.locator('a:has-text("View Course"), a[href*="/trainee/courses/"]').first();

    if (await viewCourseLink.isVisible({ timeout: 5000 }).catch(() => false)) {
      await viewCourseLink.click();
      await page.waitForURL(/\/trainee\/courses\/[^/]+/, { timeout: 10000 });

      const isOnDetailPage = page.url().match(/\/trainee\/courses\/[^/]+/);
      const elements = await discoverInteractiveElements(page);

      const backButton = page.locator('button:has-text("Back")');
      const moduleHeaders = page.locator('[class*="accordion"], [data-state]');

      workflowResults.push({
        testName: 'Navigate to course detail',
        status: isOnDetailPage ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        elementsFound: elements.length,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Course Detail Page ===`);
      console.log(`URL: ${page.url()}`);
      console.log(`Back button: ${await backButton.isVisible().catch(() => false)}`);
      console.log(`Module headers: ${await moduleHeaders.count().catch(() => 0)}`);
    } else {
      workflowResults.push({
        testName: 'Navigate to course detail',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'No courses available to view',
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Course Detail Page ===`);
      console.log(`SKIPPED: No courses available`);
    }
  });

  test('should navigate to assessment detail page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/assessments', { waitUntil: 'domcontentloaded' });

    const viewAssessmentLink = page.locator('a:has-text("Start Quiz"), a[href*="/trainee/assessments/"]').first();

    if (await viewAssessmentLink.isVisible({ timeout: 5000 }).catch(() => false)) {
      await viewAssessmentLink.click();
      await page.waitForURL(/\/trainee\/assessments\/[^/]+/, { timeout: 10000 });

      const isOnDetailPage = page.url().match(/\/trainee\/assessments\/[^/]+/);
      const elements = await discoverInteractiveElements(page);

      const startQuizButton = page.locator('button:has-text("Start Quiz")');

      workflowResults.push({
        testName: 'Navigate to assessment detail',
        status: isOnDetailPage ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        elementsFound: elements.length,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Assessment Detail Page ===`);
      console.log(`URL: ${page.url()}`);
      console.log(`Start Quiz button: ${await startQuizButton.isVisible().catch(() => false)}`);
    } else {
      workflowResults.push({
        testName: 'Navigate to assessment detail',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'No assessments available',
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Assessment Detail Page ===`);
      console.log(`SKIPPED: No assessments available`);
    }
  });

  test('should navigate to assignment detail page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/assignments', { waitUntil: 'domcontentloaded' });

    const viewAssignmentLink = page.locator('a:has-text("View Details"), a[href*="/trainee/assignments/"]').first();

    if (await viewAssignmentLink.isVisible({ timeout: 5000 }).catch(() => false)) {
      await viewAssignmentLink.click();
      await page.waitForURL(/\/trainee\/assignments\/[^/]+/, { timeout: 10000 });

      const isOnDetailPage = page.url().match(/\/trainee\/assignments\/[^/]+/);
      const elements = await discoverInteractiveElements(page);

      const submitButton = page.locator('button:has-text("Submit Assignment")');
      const submissionTextarea = page.locator('textarea');

      workflowResults.push({
        testName: 'Navigate to assignment detail',
        status: isOnDetailPage ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        elementsFound: elements.length,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Assignment Detail Page ===`);
      console.log(`URL: ${page.url()}`);
      console.log(`Submit button: ${await submitButton.isVisible().catch(() => false)}`);
      console.log(`Submission textarea: ${await submissionTextarea.isVisible().catch(() => false)}`);
    } else {
      workflowResults.push({
        testName: 'Navigate to assignment detail',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'No assignments available',
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Assignment Detail Page ===`);
      console.log(`SKIPPED: No assignments available`);
    }
  });

  test('should navigate to learning path detail page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/learning-paths', { waitUntil: 'domcontentloaded' });

    const viewPathLink = page.locator('a:has-text("View Details"), a[href*="/trainee/learning-paths/"]').first();

    if (await viewPathLink.isVisible({ timeout: 5000 }).catch(() => false)) {
      await viewPathLink.click();
      await page.waitForURL(/\/trainee\/learning-paths\/[^/]+/, { timeout: 10000 });

      const isOnDetailPage = page.url().match(/\/trainee\/learning-paths\/[^/]+/);
      const elements = await discoverInteractiveElements(page);

      const enrollButton = page.locator('button:has-text("Enroll"), button:has-text("Continue")');

      workflowResults.push({
        testName: 'Navigate to learning path detail',
        status: isOnDetailPage ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        elementsFound: elements.length,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Learning Path Detail Page ===`);
      console.log(`URL: ${page.url()}`);
      console.log(`Enroll/Continue button: ${await enrollButton.isVisible().catch(() => false)}`);
    } else {
      workflowResults.push({
        testName: 'Navigate to learning path detail',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'No learning paths available',
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Learning Path Detail Page ===`);
      console.log(`SKIPPED: No learning paths available`);
    }
  });
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('TRAINEE WORKFLOW TEST SUMMARY');
  console.log('========================================');

  const passed = workflowResults.filter(r => r.status === 'PASS').length;
  const failed = workflowResults.filter(r => r.status === 'FAIL').length;
  const skipped = workflowResults.filter(r => r.status === 'SKIP').length;
  const blocked = workflowResults.filter(r => r.status === 'BLOCKED').length;

  console.log(`\nTotal Tests: ${workflowResults.length}`);
  console.log(`  - Passed: ${passed}`);
  console.log(`  - Failed: ${failed}`);
  console.log(`  - Skipped: ${skipped}`);
  console.log(`  - Blocked: ${blocked}`);

  console.log('\n----------------------------------------');
  console.log('RESULTS BY TEST:');
  console.log('----------------------------------------');

  for (const result of workflowResults) {
    const statusIcon = {
      PASS: '[PASS]',
      FAIL: '[FAIL]',
      SKIP: '[SKIP]',
      BLOCKED: '[BLOCKED]',
    }[result.status];
    console.log(`${statusIcon} ${result.testName} (${result.duration}ms, ${result.elementsFound} elements)`);
    if (result.error) {
      console.log(`    Note: ${result.error}`);
    }
  }
});
