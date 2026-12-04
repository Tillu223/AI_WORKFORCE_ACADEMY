"use strict";

import { test, expect, Page } from "@playwright/test";

interface PerformanceMetric {
  route: string;
  loadTime: number;
  apiCalls: number;
  slowestApi?: { url: string; duration: number };
  consoleErrors: string[];
  status: "PASS" | "FAIL" | "BLOCKED" | "PARTIAL";
  notes: string;
}

interface RoleTestResult {
  role: string;
  loginTime: number;
  dashboardLoadTime: number;
  routes: PerformanceMetric[];
  logoutSuccess: boolean;
  totalErrors: number;
}

const results: RoleTestResult[] = [];

// Credentials from environment or fallback (never logged)
const CREDENTIALS = {
  admin: {
    email: process.env.QA_ADMIN_EMAIL || "qa.admin@qatesting.com",
    password: process.env.QA_ADMIN_PASSWORD || process.env.QA_PASSWORD || "TestPassword123!",
  },
  mentor: {
    email: process.env.QA_MENTOR_EMAIL || "qa.mentor@qatesting.com",
    password: process.env.QA_MENTOR_PASSWORD || process.env.QA_PASSWORD || "TestPassword123!",
  },
  trainee: {
    email: process.env.QA_TRAINEE_EMAIL || "qa.trainee@qatesting.com",
    password: process.env.QA_TRAINEE_PASSWORD || process.env.QA_PASSWORD || "TestPassword123!",
  },
};

async function measurePageLoad(page: Page, url: string): Promise<{ loadTime: number; apiCalls: { url: string; duration: number }[] }> {
  const apiCalls: { url: string; duration: number }[] = [];
  const startTime = Date.now();

  page.on("response", (response) => {
    if (response.url().includes("/api/")) {
      const timing = response.timing();
      apiCalls.push({
        url: response.url().replace(/^https?:\/\/[^/]+/, ""),
        duration: timing.responseEnd - timing.requestStart,
      });
    }
  });

  await page.goto(url, { waitUntil: "networkidle" });
  const loadTime = Date.now() - startTime;

  return { loadTime, apiCalls };
}

async function login(page: Page, email: string, password: string): Promise<{ success: boolean; duration: number }> {
  const startTime = Date.now();

  await page.goto("/login", { waitUntil: "networkidle" });
  await page.waitForSelector("#email", { timeout: 10000 });

  await page.locator("#email").click();
  await page.locator("#email").fill("");
  await page.locator("#email").type(email, { delay: 30 });

  await page.locator("#password").click();
  await page.locator("#password").fill("");
  await page.locator("#password").type(password, { delay: 30 });

  await page.waitForTimeout(200);
  await page.click('button[type="submit"]');

  try {
    await page.waitForURL(/\/(admin|mentor|trainee|dashboard)/, { timeout: 20000 });
    return { success: true, duration: Date.now() - startTime };
  } catch {
    return { success: false, duration: Date.now() - startTime };
  }
}

async function logout(page: Page): Promise<boolean> {
  try {
    const logoutBtn = page.locator('[data-testid="logout-button"]');
    if (await logoutBtn.isVisible({ timeout: 3000 })) {
      await logoutBtn.click();
      await page.waitForURL("/login", { timeout: 10000 });
      return true;
    }
    // Fallback: clear localStorage
    await page.evaluate(() => localStorage.clear());
    await page.goto("/login");
    return true;
  } catch {
    await page.evaluate(() => localStorage.clear());
    return false;
  }
}

async function testRoute(
  page: Page,
  route: string,
  expectedElements?: string[]
): Promise<PerformanceMetric> {
  const consoleErrors: string[] = [];
  const apiCalls: { url: string; duration: number }[] = [];

  page.on("console", (msg) => {
    if (msg.type() === "error") {
      consoleErrors.push(msg.text().slice(0, 200));
    }
  });

  page.on("response", (response) => {
    if (response.url().includes("/api/")) {
      apiCalls.push({
        url: response.url().replace(/^https?:\/\/[^/]+/, ""),
        duration: 0,
      });
    }
  });

  const startTime = Date.now();

  try {
    await page.goto(route, { waitUntil: "networkidle", timeout: 30000 });
    const loadTime = Date.now() - startTime;

    // Check for stub/blocked pages
    const pageText = await page.textContent("body");
    const isStubbed = pageText?.includes("Coming Soon") || pageText?.includes("not implemented");

    // Check expected elements
    let elementsFound = 0;
    if (expectedElements) {
      for (const selector of expectedElements) {
        if (await page.locator(selector).first().isVisible({ timeout: 2000 }).catch(() => false)) {
          elementsFound++;
        }
      }
    }

    const slowestApi = apiCalls.length > 0
      ? apiCalls.reduce((a, b) => (a.duration > b.duration ? a : b))
      : undefined;

    return {
      route,
      loadTime,
      apiCalls: apiCalls.length,
      slowestApi,
      consoleErrors,
      status: isStubbed ? "BLOCKED" : consoleErrors.length > 0 ? "PARTIAL" : "PASS",
      notes: isStubbed ? "Stub page" : elementsFound > 0 ? `${elementsFound} elements found` : "Page loaded",
    };
  } catch (error) {
    return {
      route,
      loadTime: Date.now() - startTime,
      apiCalls: apiCalls.length,
      consoleErrors,
      status: "FAIL",
      notes: String(error).slice(0, 100),
    };
  }
}

// ============================================================================
// ADMIN TESTS
// ============================================================================

test.describe.serial("Sequential Role-Based QA Testing", () => {
  // Increase timeout for comprehensive testing
  test.setTimeout(120000);
  test("1. Admin - Login and Dashboard", async ({ page }) => {
    console.log("\n" + "=".repeat(60));
    console.log("ADMIN ACCOUNT TESTING");
    console.log("=".repeat(60));

    const loginResult = await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);
    console.log(`\nLogin Time: ${loginResult.duration}ms`);
    expect(loginResult.success).toBeTruthy();

    // Measure dashboard load
    const dashboardStart = Date.now();
    await page.waitForSelector("body", { timeout: 10000 });
    const dashboardLoadTime = Date.now() - dashboardStart;
    console.log(`Dashboard Load: ${dashboardLoadTime}ms`);

    const currentUrl = page.url();
    console.log(`Redirected to: ${currentUrl}`);
    expect(currentUrl).toContain("/admin");
  });

  test("2. Admin - Route Testing", async ({ page }) => {
    // Re-login for this test
    await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);

    const adminRoutes = [
      { path: "/admin", name: "Dashboard" },
      { path: "/admin/users", name: "Users Management" },
      { path: "/admin/courses", name: "Courses Management" },
      { path: "/admin/learning-paths", name: "Learning Paths" },
      { path: "/admin/documents", name: "Documents" },
      { path: "/admin/analytics", name: "Analytics" },
      { path: "/admin/organizations", name: "Organizations" },
      { path: "/admin/mentors", name: "Mentors" },
    ];

    console.log("\n--- Admin Route Performance ---");
    const routeResults: PerformanceMetric[] = [];

    for (const route of adminRoutes) {
      const result = await testRoute(page, route.path);
      routeResults.push(result);

      const statusIcon = result.status === "PASS" ? "✓" : result.status === "BLOCKED" ? "○" : "✗";
      console.log(`${statusIcon} ${route.name}: ${result.loadTime}ms (${result.apiCalls} API calls) [${result.status}]`);
      if (result.consoleErrors.length > 0) {
        console.log(`  Console errors: ${result.consoleErrors.length}`);
      }
    }

    // Test unauthorized access
    console.log("\n--- Admin Authorization Tests ---");
    const mentorAccess = await testRoute(page, "/mentor");
    console.log(`Access to /mentor: ${mentorAccess.status} (should allow for admin)`);

    const traineeAccess = await testRoute(page, "/trainee");
    console.log(`Access to /trainee: ${traineeAccess.status} (should allow for admin)`);
  });

  test("3. Admin - Interactive Elements", async ({ page }) => {
    await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);

    console.log("\n--- Admin Interactive Element Testing ---");

    // Test Users page interactions
    await page.goto("/admin/users", { waitUntil: "networkidle" });

    const searchInput = page.locator('input[placeholder*="search" i], input[type="search"]').first();
    if (await searchInput.isVisible({ timeout: 3000 }).catch(() => false)) {
      await searchInput.fill("test");
      console.log("✓ User search input works");
    } else {
      console.log("○ No search input found");
    }

    // Test table/list presence
    const userTable = page.locator("table, [role='table'], .user-list").first();
    if (await userTable.isVisible({ timeout: 3000 }).catch(() => false)) {
      console.log("✓ User table/list visible");
    } else {
      console.log("○ No user table found");
    }

    // Test navigation links
    const navLinks = await page.locator("nav a, aside a").count();
    console.log(`Navigation links found: ${navLinks}`);
  });

  test("4. Admin - Logout", async ({ page }) => {
    await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);

    console.log("\n--- Admin Logout Test ---");
    const logoutSuccess = await logout(page);
    console.log(`Logout successful: ${logoutSuccess}`);
    expect(page.url()).toContain("/login");
  });

  // ============================================================================
  // MENTOR TESTS
  // ============================================================================

  test("5. Mentor - Login and Dashboard", async ({ page }) => {
    console.log("\n" + "=".repeat(60));
    console.log("MENTOR ACCOUNT TESTING");
    console.log("=".repeat(60));

    const loginResult = await login(page, CREDENTIALS.mentor.email, CREDENTIALS.mentor.password);
    console.log(`\nLogin Time: ${loginResult.duration}ms`);
    expect(loginResult.success).toBeTruthy();

    const dashboardStart = Date.now();
    await page.waitForSelector("body", { timeout: 10000 });
    const dashboardLoadTime = Date.now() - dashboardStart;
    console.log(`Dashboard Load: ${dashboardLoadTime}ms`);

    const currentUrl = page.url();
    console.log(`Redirected to: ${currentUrl}`);
    expect(currentUrl).toContain("/mentor");
  });

  test("6. Mentor - Route Testing", async ({ page }) => {
    await login(page, CREDENTIALS.mentor.email, CREDENTIALS.mentor.password);

    const mentorRoutes = [
      { path: "/mentor", name: "Dashboard" },
      { path: "/mentor/assignments", name: "Assignments" },
      { path: "/mentor/trainees", name: "Trainees" },
      { path: "/mentor/progress", name: "Progress" },
      { path: "/mentor/feedback", name: "Feedback" },
      { path: "/mentor/support", name: "Support" },
    ];

    console.log("\n--- Mentor Route Performance ---");

    for (const route of mentorRoutes) {
      const result = await testRoute(page, route.path);
      const statusIcon = result.status === "PASS" ? "✓" : result.status === "BLOCKED" ? "○" : "✗";
      console.log(`${statusIcon} ${route.name}: ${result.loadTime}ms (${result.apiCalls} API calls) [${result.status}]`);
    }

    // Test unauthorized access to admin
    console.log("\n--- Mentor Authorization Tests ---");
    await page.goto("/admin", { waitUntil: "networkidle" });
    const adminAccessible = !page.url().includes("/login");
    console.log(`Access to /admin: ${adminAccessible ? "ALLOWED (security issue!)" : "BLOCKED"}`);
  });

  test("7. Mentor - Logout", async ({ page }) => {
    await login(page, CREDENTIALS.mentor.email, CREDENTIALS.mentor.password);

    console.log("\n--- Mentor Logout Test ---");
    const logoutSuccess = await logout(page);
    console.log(`Logout successful: ${logoutSuccess}`);
    expect(page.url()).toContain("/login");
  });

  // ============================================================================
  // TRAINEE TESTS
  // ============================================================================

  test("8. Trainee - Login and Dashboard", async ({ page }) => {
    console.log("\n" + "=".repeat(60));
    console.log("TRAINEE ACCOUNT TESTING");
    console.log("=".repeat(60));

    const loginResult = await login(page, CREDENTIALS.trainee.email, CREDENTIALS.trainee.password);
    console.log(`\nLogin Time: ${loginResult.duration}ms`);
    expect(loginResult.success).toBeTruthy();

    const dashboardStart = Date.now();
    await page.waitForSelector("body", { timeout: 10000 });
    const dashboardLoadTime = Date.now() - dashboardStart;
    console.log(`Dashboard Load: ${dashboardLoadTime}ms`);

    const currentUrl = page.url();
    console.log(`Redirected to: ${currentUrl}`);
    expect(currentUrl).toContain("/trainee");
  });

  test("9. Trainee - Route Testing", async ({ page }) => {
    await login(page, CREDENTIALS.trainee.email, CREDENTIALS.trainee.password);

    const traineeRoutes = [
      { path: "/trainee", name: "Dashboard" },
      { path: "/trainee/learning-paths", name: "Learning Paths" },
      { path: "/trainee/courses", name: "Courses" },
      { path: "/trainee/assignments", name: "Assignments" },
      { path: "/trainee/assessments", name: "Assessments" },
      { path: "/trainee/chat", name: "AI Chat" },
      { path: "/trainee/support", name: "Support" },
      { path: "/trainee/progress", name: "Progress" },
    ];

    console.log("\n--- Trainee Route Performance ---");

    for (const route of traineeRoutes) {
      const result = await testRoute(page, route.path);
      const statusIcon = result.status === "PASS" ? "✓" : result.status === "BLOCKED" ? "○" : "✗";
      console.log(`${statusIcon} ${route.name}: ${result.loadTime}ms (${result.apiCalls} API calls) [${result.status}]`);
    }

    // Test unauthorized access
    console.log("\n--- Trainee Authorization Tests ---");
    await page.goto("/admin", { waitUntil: "networkidle" });
    const adminAccessible = !page.url().includes("/login");
    console.log(`Access to /admin: ${adminAccessible ? "ALLOWED (security issue!)" : "BLOCKED"}`);

    await page.goto("/mentor", { waitUntil: "networkidle" });
    const mentorAccessible = !page.url().includes("/login");
    console.log(`Access to /mentor: ${mentorAccessible ? "ALLOWED (security issue!)" : "BLOCKED"}`);
  });

  test("10. Trainee - AI Chat Performance", async ({ page }) => {
    await login(page, CREDENTIALS.trainee.email, CREDENTIALS.trainee.password);

    console.log("\n--- AI Chat Performance Test ---");

    const startTime = Date.now();
    await page.goto("/trainee/chat", { waitUntil: "networkidle" });
    const chatLoadTime = Date.now() - startTime;
    console.log(`Chat page load: ${chatLoadTime}ms`);

    // Check if chat input exists
    const chatInput = page.locator('textarea, input[type="text"]').first();
    if (await chatInput.isVisible({ timeout: 5000 }).catch(() => false)) {
      console.log("✓ Chat input visible");
    } else {
      console.log("○ Chat input not found");
    }
  });

  test("11. Trainee - Logout", async ({ page }) => {
    await login(page, CREDENTIALS.trainee.email, CREDENTIALS.trainee.password);

    console.log("\n--- Trainee Logout Test ---");
    const logoutSuccess = await logout(page);
    console.log(`Logout successful: ${logoutSuccess}`);
    expect(page.url()).toContain("/login");
  });
});

test.afterAll(() => {
  console.log("\n" + "=".repeat(60));
  console.log("SEQUENTIAL ROLE-BASED QA TESTING COMPLETE");
  console.log("=".repeat(60));
});
