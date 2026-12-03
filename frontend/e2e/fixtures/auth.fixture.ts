import { test as base, Page, BrowserContext } from '@playwright/test';
import { TEST_USERS } from '../utils/test-data';

export interface AuthFixtures {
  authenticatedPage: Page;
  traineeContext: BrowserContext;
  mentorContext: BrowserContext;
  adminContext: BrowserContext;
}

async function loginAs(
  page: Page,
  email: string,
  password: string
): Promise<boolean> {
  try {
    await page.goto('/login', { waitUntil: 'domcontentloaded' });

    await page.waitForSelector('input[type="email"], input[name="email"]', { timeout: 10000 });

    const emailInput = page.locator('input[type="email"], input[name="email"]').first();
    const passwordInput = page.locator('input[type="password"], input[name="password"]').first();
    const submitButton = page.locator('button[type="submit"]').first();

    await emailInput.fill(email);
    await passwordInput.fill(password);
    await submitButton.click();

    await page.waitForURL(/\/(trainee|mentor|admin|dashboard)/, { timeout: 15000 });

    return true;
  } catch (error) {
    console.error(`Login failed for ${email}:`, error);
    return false;
  }
}

export const test = base.extend<AuthFixtures>({
  authenticatedPage: async ({ page }, use) => {
    await use(page);
  },

  traineeContext: async ({ browser }, use) => {
    const context = await browser.newContext();
    const page = await context.newPage();

    const success = await loginAs(
      page,
      TEST_USERS.trainee.email,
      TEST_USERS.trainee.password
    );

    if (!success) {
      console.warn('Trainee login failed - tests may fail');
    }

    await use(context);
    await context.close();
  },

  mentorContext: async ({ browser }, use) => {
    const context = await browser.newContext();
    const page = await context.newPage();

    const success = await loginAs(
      page,
      TEST_USERS.mentor.email,
      TEST_USERS.mentor.password
    );

    if (!success) {
      console.warn('Mentor login failed - tests may fail');
    }

    await use(context);
    await context.close();
  },

  adminContext: async ({ browser }, use) => {
    const context = await browser.newContext();
    const page = await context.newPage();

    const success = await loginAs(
      page,
      TEST_USERS.admin.email,
      TEST_USERS.admin.password
    );

    if (!success) {
      console.warn('Admin login failed - tests may fail');
    }

    await use(context);
    await context.close();
  },
});

export { expect } from '@playwright/test';

export async function loginAsTrainee(page: Page): Promise<boolean> {
  return loginAs(page, TEST_USERS.trainee.email, TEST_USERS.trainee.password);
}

export async function loginAsMentor(page: Page): Promise<boolean> {
  return loginAs(page, TEST_USERS.mentor.email, TEST_USERS.mentor.password);
}

export async function loginAsAdmin(page: Page): Promise<boolean> {
  return loginAs(page, TEST_USERS.admin.email, TEST_USERS.admin.password);
}

export async function logout(page: Page): Promise<void> {
  try {
    const logoutButton = page.locator('[data-testid="logout-button"]');
    if (await logoutButton.isVisible({ timeout: 3000 })) {
      await logoutButton.click();
      await page.waitForURL('/login', { timeout: 5000 });
    } else {
      await page.evaluate(() => localStorage.clear());
      await page.goto('/login');
    }
  } catch {
    await page.evaluate(() => localStorage.clear());
    await page.goto('/login');
  }
}
