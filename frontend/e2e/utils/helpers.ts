import { Page, expect, Locator } from '@playwright/test';

export interface TestResult {
  route: string;
  status: 'PASS' | 'FAIL' | 'BLOCKED' | 'NOT_TESTED' | 'NOT_APPLICABLE';
  description: string;
  consoleErrors: string[];
  networkErrors: string[];
  visualIssues: string[];
  interactiveElements: InteractiveElement[];
  timestamp: string;
}

export interface InteractiveElement {
  type: 'button' | 'link' | 'input' | 'select' | 'checkbox' | 'tab' | 'modal' | 'other';
  name: string;
  selector: string;
  tested: boolean;
  result: 'PASS' | 'FAIL' | 'BLOCKED' | 'NOT_TESTED';
  notes: string;
}

export interface PageAudit {
  route: string;
  title: string;
  loadTime: number;
  consoleErrors: string[];
  networkErrors: NetworkError[];
  interactiveElements: ElementInfo[];
}

export interface NetworkError {
  url: string;
  status: number;
  method: string;
}

export interface ElementInfo {
  type: string;
  text: string;
  selector: string;
  visible: boolean;
  enabled: boolean;
}

export async function collectConsoleErrors(page: Page): Promise<string[]> {
  const errors: string[] = [];
  page.on('console', msg => {
    if (msg.type() === 'error') {
      errors.push(msg.text());
    }
  });
  return errors;
}

export async function collectNetworkErrors(page: Page): Promise<NetworkError[]> {
  const errors: NetworkError[] = [];
  page.on('response', response => {
    const status = response.status();
    if (status >= 400) {
      errors.push({
        url: response.url(),
        status,
        method: response.request().method(),
      });
    }
  });
  return errors;
}

export async function discoverInteractiveElements(page: Page): Promise<ElementInfo[]> {
  const elements: ElementInfo[] = [];

  const selectors = [
    { type: 'button', selector: 'button:visible' },
    { type: 'link', selector: 'a[href]:visible' },
    { type: 'input', selector: 'input:visible' },
    { type: 'select', selector: 'select:visible' },
    { type: 'textarea', selector: 'textarea:visible' },
    { type: 'checkbox', selector: 'input[type="checkbox"]:visible' },
    { type: 'radio', selector: 'input[type="radio"]:visible' },
  ];

  for (const { type, selector } of selectors) {
    try {
      const locators = await page.locator(selector).all();
      for (const locator of locators) {
        try {
          const text = await locator.textContent({ timeout: 1000 }).catch(() => '');
          const isVisible = await locator.isVisible().catch(() => false);
          const isEnabled = await locator.isEnabled().catch(() => false);

          elements.push({
            type,
            text: (text || '').trim().slice(0, 100),
            selector: await getUniqueSelector(locator),
            visible: isVisible,
            enabled: isEnabled,
          });
        } catch {
          // Skip elements that can't be accessed
        }
      }
    } catch {
      // Skip selector types that fail
    }
  }

  return elements;
}

async function getUniqueSelector(locator: Locator): Promise<string> {
  try {
    const testId = await locator.getAttribute('data-testid');
    if (testId) return `[data-testid="${testId}"]`;

    const id = await locator.getAttribute('id');
    if (id) return `#${id}`;

    const ariaLabel = await locator.getAttribute('aria-label');
    if (ariaLabel) return `[aria-label="${ariaLabel}"]`;

    return locator.toString();
  } catch {
    return 'unknown';
  }
}

export async function waitForPageLoad(page: Page, timeout = 10000): Promise<void> {
  await page.waitForLoadState('domcontentloaded', { timeout });
}

export async function login(page: Page, email: string, password: string): Promise<boolean> {
  try {
    await page.goto('/login');
    await page.waitForSelector('input[type="email"]', { timeout: 5000 });

    await page.fill('input[type="email"]', email);
    await page.fill('input[type="password"]', password);
    await page.click('button[type="submit"]');

    await page.waitForURL(/\/(trainee|mentor|admin|dashboard)/, { timeout: 10000 });
    return true;
  } catch (error) {
    console.error('Login failed:', error);
    return false;
  }
}

export async function logout(page: Page): Promise<void> {
  try {
    await page.goto('/settings');
    await page.click('text=Sign Out');
    await page.waitForURL('/login', { timeout: 5000 });
  } catch {
    await page.evaluate(() => {
      localStorage.clear();
    });
    await page.goto('/login');
  }
}

export async function checkPageAccessibility(page: Page): Promise<string[]> {
  const issues: string[] = [];

  const imagesWithoutAlt = await page.locator('img:not([alt])').count();
  if (imagesWithoutAlt > 0) {
    issues.push(`${imagesWithoutAlt} images without alt text`);
  }

  const buttonsWithoutText = await page.locator('button:not([aria-label]):empty').count();
  if (buttonsWithoutText > 0) {
    issues.push(`${buttonsWithoutText} buttons without accessible text`);
  }

  return issues;
}

export async function inspectVisualLayout(page: Page): Promise<string[]> {
  const issues: string[] = [];

  const hasOverflow = await page.evaluate(() => {
    const body = document.body;
    return body.scrollWidth > window.innerWidth;
  });

  if (hasOverflow) {
    issues.push('Horizontal overflow detected');
  }

  return issues;
}

export function formatTimestamp(): string {
  return new Date().toISOString();
}

export async function safeClick(page: Page, selector: string, options?: { timeout?: number }): Promise<boolean> {
  try {
    await page.click(selector, { timeout: options?.timeout || 5000 });
    return true;
  } catch {
    return false;
  }
}

export async function safeFill(page: Page, selector: string, value: string): Promise<boolean> {
  try {
    await page.fill(selector, value, { timeout: 5000 });
    return true;
  } catch {
    return false;
  }
}

export async function checkElementExists(page: Page, selector: string): Promise<boolean> {
  try {
    await page.waitForSelector(selector, { timeout: 3000 });
    return true;
  } catch {
    return false;
  }
}
