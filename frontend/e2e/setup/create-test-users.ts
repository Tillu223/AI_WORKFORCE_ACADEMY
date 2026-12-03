import { chromium, Browser, Page } from '@playwright/test';
import { TEST_USERS } from '../utils/test-data';

async function createTestUser(
  page: Page,
  email: string,
  password: string,
  fullName: string,
  role: string
): Promise<{ success: boolean; message: string }> {
  try {
    await page.goto('/register', { waitUntil: 'domcontentloaded', timeout: 10000 });

    const currentUrl = page.url();
    if (!currentUrl.includes('/register')) {
      return {
        success: false,
        message: `Registration page not found (redirected to ${currentUrl})`,
      };
    }

    const nameInput = page.locator('input[name="name"], input[name="fullName"]').first();
    const emailInput = page.locator('input[type="email"], input[name="email"]').first();
    const passwordInput = page.locator('input[type="password"], input[name="password"]').first();
    const roleSelect = page.locator('select[name="role"]');
    const submitButton = page.locator('button[type="submit"]');

    if (await nameInput.isVisible({ timeout: 3000 })) {
      await nameInput.fill(fullName);
    }
    await emailInput.fill(email);
    await passwordInput.fill(password);

    if (await roleSelect.isVisible({ timeout: 1000 }).catch(() => false)) {
      await roleSelect.selectOption(role);
    }

    await submitButton.click();
    await page.waitForTimeout(2000);

    const afterUrl = page.url();
    if (afterUrl.includes('/login') || afterUrl.includes('/dashboard') || !afterUrl.includes('/register')) {
      return { success: true, message: `User ${email} created successfully` };
    }

    return { success: false, message: `Registration may have failed for ${email}` };
  } catch (error) {
    return { success: false, message: `Error creating ${email}: ${error}` };
  }
}

async function main() {
  console.log('===========================================');
  console.log('TEST USER SETUP');
  console.log('===========================================\n');

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();
  const page = await context.newPage();

  const results: { email: string; result: { success: boolean; message: string } }[] = [];

  for (const [role, user] of Object.entries(TEST_USERS)) {
    console.log(`\nCreating ${role} user: ${user.email}...`);
    const result = await createTestUser(page, user.email, user.password, user.fullName, user.role);
    results.push({ email: user.email, result });
    console.log(`  ${result.success ? 'SUCCESS' : 'FAILED'}: ${result.message}`);
  }

  await browser.close();

  console.log('\n===========================================');
  console.log('SUMMARY');
  console.log('===========================================');

  const successful = results.filter(r => r.result.success).length;
  console.log(`Created: ${successful}/${results.length} test users`);

  if (successful < results.length) {
    console.log('\nNOTE: Some users may already exist or registration is not available.');
    console.log('You may need to create test users manually via the backend API or database.');
    console.log('\nRequired test users:');
    for (const [role, user] of Object.entries(TEST_USERS)) {
      console.log(`  - ${user.email} (${role})`);
    }
  }
}

main().catch(console.error);
