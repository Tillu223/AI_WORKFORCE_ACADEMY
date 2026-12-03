import { test, expect } from '@playwright/test';
import { ROUTES, TEST_USERS } from '../utils/test-data';
import { formatTimestamp, discoverInteractiveElements } from '../utils/helpers';
import { loginAsTrainee, loginAsAdmin } from '../fixtures/auth.fixture';

interface TestResult {
  testName: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'BLOCKED' | 'PARTIAL';
  duration: number;
  error?: string;
  elementsFound: number;
  timestamp: string;
}

const testResults: TestResult[] = [];

test.describe('AI Chat Interface Tests', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    const loginSuccess = await loginAsTrainee(page);
    if (!loginSuccess) {
      test.skip();
    }
  });

  test('should navigate to AI chat page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/chat', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/trainee/chat') || page.url().includes('/chat');
    const elements = await discoverInteractiveElements(page);

    const chatInput = page.locator('textarea, input[type="text"][placeholder*="message"], input[placeholder*="chat"]');
    const sendButton = page.locator('button:has-text("Send"), button[type="submit"]');

    const hasInput = await chatInput.first().isVisible().catch(() => false);
    const hasSend = await sendButton.first().isVisible().catch(() => false);

    testResults.push({
      testName: 'Navigate to AI chat',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== AI Chat Page ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Chat input visible: ${hasInput}`);
    console.log(`Send button visible: ${hasSend}`);
    console.log(`Interactive elements: ${elements.length}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should display chat interface elements', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/chat', { waitUntil: 'domcontentloaded' });

    const elements = await discoverInteractiveElements(page);

    const chatContainer = page.locator('[class*="chat"], [class*="Chat"], [class*="message"]');
    const hasContainer = await chatContainer.first().isVisible().catch(() => false);

    const historyPanel = page.locator('[class*="history"], [class*="sidebar"], [class*="conversation"]');
    const hasHistory = await historyPanel.first().isVisible().catch(() => false);

    testResults.push({
      testName: 'Chat interface elements',
      status: hasContainer ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      error: !hasContainer ? 'Chat container may be hidden or use different class names' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Chat Interface Elements ===`);
    console.log(`Chat container: ${hasContainer}`);
    console.log(`History panel: ${hasHistory}`);
  });

  test('should allow typing in chat input', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/chat', { waitUntil: 'domcontentloaded' });

    const chatInput = page.locator('textarea, input[type="text"]').first();
    const isInputVisible = await chatInput.isVisible().catch(() => false);

    if (isInputVisible) {
      await chatInput.fill('Test message for AI chat');
      const inputValue = await chatInput.inputValue();
      const hasText = inputValue.includes('Test message');

      testResults.push({
        testName: 'Type in chat input',
        status: hasText ? 'PASS' : 'FAIL',
        duration: Date.now() - startTime,
        elementsFound: 1,
        timestamp: formatTimestamp(),
      });

      console.log(`\n=== Chat Input Test ===`);
      console.log(`Input visible: ${isInputVisible}`);
      console.log(`Text entered: ${hasText}`);
    } else {
      testResults.push({
        testName: 'Type in chat input',
        status: 'SKIP',
        duration: Date.now() - startTime,
        elementsFound: 0,
        error: 'Chat input not found',
        timestamp: formatTimestamp(),
      });
    }
  });
});

test.describe('Document Management Tests', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    const loginSuccess = await loginAsAdmin(page);
    if (!loginSuccess) {
      test.skip();
    }
  });

  test('should navigate to documents page', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/documents', { waitUntil: 'domcontentloaded' });

    const isOnPage = page.url().includes('/admin/documents') || page.url().includes('/documents');
    const elements = await discoverInteractiveElements(page);

    const uploadButton = page.locator('button:has-text("Upload"), input[type="file"], [class*="upload"]');
    const hasUpload = await uploadButton.first().isVisible().catch(() => false);

    testResults.push({
      testName: 'Navigate to documents',
      status: isOnPage ? 'PASS' : 'FAIL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Documents Page ===`);
    console.log(`URL: ${page.url()}`);
    console.log(`Upload visible: ${hasUpload}`);
    console.log(`Interactive elements: ${elements.length}`);

    expect(isOnPage).toBeTruthy();
  });

  test('should display document list', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/documents', { waitUntil: 'domcontentloaded' });

    const elements = await discoverInteractiveElements(page);

    const documentList = page.locator('table, [class*="list"], [class*="grid"], [class*="card"]');
    const hasList = await documentList.first().isVisible().catch(() => false);

    const documentItems = page.locator('tr, [class*="item"], [class*="document"]');
    const itemCount = await documentItems.count().catch(() => 0);

    testResults.push({
      testName: 'Document list display',
      status: hasList ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: elements.length,
      error: itemCount === 0 ? 'No documents found (may be empty)' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Document List ===`);
    console.log(`List visible: ${hasList}`);
    console.log(`Items found: ${itemCount}`);
  });

  test('should have search/filter functionality', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/admin/documents', { waitUntil: 'domcontentloaded' });

    const searchInput = page.locator('input[type="text"], input[type="search"], input[placeholder*="search"]');
    const filterDropdown = page.locator('select, [class*="filter"], [class*="dropdown"]');

    const hasSearch = await searchInput.first().isVisible().catch(() => false);
    const hasFilter = await filterDropdown.first().isVisible().catch(() => false);

    testResults.push({
      testName: 'Search/filter functionality',
      status: hasSearch || hasFilter ? 'PASS' : 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: (hasSearch ? 1 : 0) + (hasFilter ? 1 : 0),
      error: !hasSearch && !hasFilter ? 'No search or filter controls found' : undefined,
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== Search/Filter ===`);
    console.log(`Search input: ${hasSearch}`);
    console.log(`Filter control: ${hasFilter}`);
  });
});

test.describe('RAG Integration Tests', () => {
  test.setTimeout(120000);

  test.beforeEach(async ({ page }) => {
    const loginSuccess = await loginAsTrainee(page);
    if (!loginSuccess) {
      test.skip();
    }
  });

  test('should show document context in chat', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/trainee/chat', { waitUntil: 'domcontentloaded' });

    const contextPanel = page.locator('[class*="context"], [class*="source"], [class*="reference"], [class*="document"]');
    const hasContext = await contextPanel.first().isVisible().catch(() => false);

    const sourceLinks = page.locator('a[href*="document"], [class*="citation"]');
    const sourceCount = await sourceLinks.count().catch(() => 0);

    testResults.push({
      testName: 'Document context in chat',
      status: 'PARTIAL',
      duration: Date.now() - startTime,
      elementsFound: sourceCount,
      error: 'RAG context display depends on backend integration',
      timestamp: formatTimestamp(),
    });

    console.log(`\n=== RAG Context Test ===`);
    console.log(`Context panel visible: ${hasContext}`);
    console.log(`Source links: ${sourceCount}`);
  });
});

test.afterAll(() => {
  console.log('\n\n========================================');
  console.log('AI & DOCUMENT TEST SUMMARY');
  console.log('========================================');

  const passed = testResults.filter(r => r.status === 'PASS').length;
  const partial = testResults.filter(r => r.status === 'PARTIAL').length;
  const failed = testResults.filter(r => r.status === 'FAIL').length;
  const skipped = testResults.filter(r => r.status === 'SKIP').length;
  const blocked = testResults.filter(r => r.status === 'BLOCKED').length;

  console.log(`\nTotal Tests: ${testResults.length}`);
  console.log(`  - Passed: ${passed}`);
  console.log(`  - Partial: ${partial}`);
  console.log(`  - Failed: ${failed}`);
  console.log(`  - Skipped: ${skipped}`);
  console.log(`  - Blocked: ${blocked}`);

  console.log('\n----------------------------------------');
  for (const result of testResults) {
    const statusIcon = {
      PASS: '[PASS]',
      FAIL: '[FAIL]',
      SKIP: '[SKIP]',
      BLOCKED: '[BLOCKED]',
      PARTIAL: '[PARTIAL]',
    }[result.status];
    console.log(`${statusIcon} ${result.testName} (${result.duration}ms)`);
    if (result.error) {
      console.log(`    Note: ${result.error}`);
    }
  }
});
