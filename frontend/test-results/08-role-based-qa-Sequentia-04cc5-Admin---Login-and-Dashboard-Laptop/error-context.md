# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 08-role-based-qa.spec.ts >> Sequential Role-Based QA Testing >> 1. Admin - Login and Dashboard
- Location: e2e\tests\08-role-based-qa.spec.ts:180:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  87  | async function logout(page: Page): Promise<boolean> {
  88  |   try {
  89  |     const logoutBtn = page.locator('[data-testid="logout-button"]');
  90  |     if (await logoutBtn.isVisible({ timeout: 3000 })) {
  91  |       await logoutBtn.click();
  92  |       await page.waitForURL("/login", { timeout: 10000 });
  93  |       return true;
  94  |     }
  95  |     // Fallback: clear localStorage
  96  |     await page.evaluate(() => localStorage.clear());
  97  |     await page.goto("/login");
  98  |     return true;
  99  |   } catch {
  100 |     await page.evaluate(() => localStorage.clear());
  101 |     return false;
  102 |   }
  103 | }
  104 | 
  105 | async function testRoute(
  106 |   page: Page,
  107 |   route: string,
  108 |   expectedElements?: string[]
  109 | ): Promise<PerformanceMetric> {
  110 |   const consoleErrors: string[] = [];
  111 |   const apiCalls: { url: string; duration: number }[] = [];
  112 | 
  113 |   page.on("console", (msg) => {
  114 |     if (msg.type() === "error") {
  115 |       consoleErrors.push(msg.text().slice(0, 200));
  116 |     }
  117 |   });
  118 | 
  119 |   page.on("response", (response) => {
  120 |     if (response.url().includes("/api/")) {
  121 |       apiCalls.push({
  122 |         url: response.url().replace(/^https?:\/\/[^/]+/, ""),
  123 |         duration: 0,
  124 |       });
  125 |     }
  126 |   });
  127 | 
  128 |   const startTime = Date.now();
  129 | 
  130 |   try {
  131 |     await page.goto(route, { waitUntil: "networkidle", timeout: 30000 });
  132 |     const loadTime = Date.now() - startTime;
  133 | 
  134 |     // Check for stub/blocked pages
  135 |     const pageText = await page.textContent("body");
  136 |     const isStubbed = pageText?.includes("Coming Soon") || pageText?.includes("not implemented");
  137 | 
  138 |     // Check expected elements
  139 |     let elementsFound = 0;
  140 |     if (expectedElements) {
  141 |       for (const selector of expectedElements) {
  142 |         if (await page.locator(selector).first().isVisible({ timeout: 2000 }).catch(() => false)) {
  143 |           elementsFound++;
  144 |         }
  145 |       }
  146 |     }
  147 | 
  148 |     const slowestApi = apiCalls.length > 0
  149 |       ? apiCalls.reduce((a, b) => (a.duration > b.duration ? a : b))
  150 |       : undefined;
  151 | 
  152 |     return {
  153 |       route,
  154 |       loadTime,
  155 |       apiCalls: apiCalls.length,
  156 |       slowestApi,
  157 |       consoleErrors,
  158 |       status: isStubbed ? "BLOCKED" : consoleErrors.length > 0 ? "PARTIAL" : "PASS",
  159 |       notes: isStubbed ? "Stub page" : elementsFound > 0 ? `${elementsFound} elements found` : "Page loaded",
  160 |     };
  161 |   } catch (error) {
  162 |     return {
  163 |       route,
  164 |       loadTime: Date.now() - startTime,
  165 |       apiCalls: apiCalls.length,
  166 |       consoleErrors,
  167 |       status: "FAIL",
  168 |       notes: String(error).slice(0, 100),
  169 |     };
  170 |   }
  171 | }
  172 | 
  173 | // ============================================================================
  174 | // ADMIN TESTS
  175 | // ============================================================================
  176 | 
  177 | test.describe.serial("Sequential Role-Based QA Testing", () => {
  178 |   // Increase timeout for comprehensive testing
  179 |   test.setTimeout(120000);
  180 |   test("1. Admin - Login and Dashboard", async ({ page }) => {
  181 |     console.log("\n" + "=".repeat(60));
  182 |     console.log("ADMIN ACCOUNT TESTING");
  183 |     console.log("=".repeat(60));
  184 | 
  185 |     const loginResult = await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);
  186 |     console.log(`\nLogin Time: ${loginResult.duration}ms`);
> 187 |     expect(loginResult.success).toBeTruthy();
      |                                 ^ Error: expect(received).toBeTruthy()
  188 | 
  189 |     // Measure dashboard load
  190 |     const dashboardStart = Date.now();
  191 |     await page.waitForSelector("body", { timeout: 10000 });
  192 |     const dashboardLoadTime = Date.now() - dashboardStart;
  193 |     console.log(`Dashboard Load: ${dashboardLoadTime}ms`);
  194 | 
  195 |     const currentUrl = page.url();
  196 |     console.log(`Redirected to: ${currentUrl}`);
  197 |     expect(currentUrl).toContain("/admin");
  198 |   });
  199 | 
  200 |   test("2. Admin - Route Testing", async ({ page }) => {
  201 |     // Re-login for this test
  202 |     await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);
  203 | 
  204 |     const adminRoutes = [
  205 |       { path: "/admin", name: "Dashboard" },
  206 |       { path: "/admin/users", name: "Users Management" },
  207 |       { path: "/admin/courses", name: "Courses Management" },
  208 |       { path: "/admin/learning-paths", name: "Learning Paths" },
  209 |       { path: "/admin/documents", name: "Documents" },
  210 |       { path: "/admin/analytics", name: "Analytics" },
  211 |       { path: "/admin/organizations", name: "Organizations" },
  212 |       { path: "/admin/mentors", name: "Mentors" },
  213 |     ];
  214 | 
  215 |     console.log("\n--- Admin Route Performance ---");
  216 |     const routeResults: PerformanceMetric[] = [];
  217 | 
  218 |     for (const route of adminRoutes) {
  219 |       const result = await testRoute(page, route.path);
  220 |       routeResults.push(result);
  221 | 
  222 |       const statusIcon = result.status === "PASS" ? "✓" : result.status === "BLOCKED" ? "○" : "✗";
  223 |       console.log(`${statusIcon} ${route.name}: ${result.loadTime}ms (${result.apiCalls} API calls) [${result.status}]`);
  224 |       if (result.consoleErrors.length > 0) {
  225 |         console.log(`  Console errors: ${result.consoleErrors.length}`);
  226 |       }
  227 |     }
  228 | 
  229 |     // Test unauthorized access
  230 |     console.log("\n--- Admin Authorization Tests ---");
  231 |     const mentorAccess = await testRoute(page, "/mentor");
  232 |     console.log(`Access to /mentor: ${mentorAccess.status} (should allow for admin)`);
  233 | 
  234 |     const traineeAccess = await testRoute(page, "/trainee");
  235 |     console.log(`Access to /trainee: ${traineeAccess.status} (should allow for admin)`);
  236 |   });
  237 | 
  238 |   test("3. Admin - Interactive Elements", async ({ page }) => {
  239 |     await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);
  240 | 
  241 |     console.log("\n--- Admin Interactive Element Testing ---");
  242 | 
  243 |     // Test Users page interactions
  244 |     await page.goto("/admin/users", { waitUntil: "networkidle" });
  245 | 
  246 |     const searchInput = page.locator('input[placeholder*="search" i], input[type="search"]').first();
  247 |     if (await searchInput.isVisible({ timeout: 3000 }).catch(() => false)) {
  248 |       await searchInput.fill("test");
  249 |       console.log("✓ User search input works");
  250 |     } else {
  251 |       console.log("○ No search input found");
  252 |     }
  253 | 
  254 |     // Test table/list presence
  255 |     const userTable = page.locator("table, [role='table'], .user-list").first();
  256 |     if (await userTable.isVisible({ timeout: 3000 }).catch(() => false)) {
  257 |       console.log("✓ User table/list visible");
  258 |     } else {
  259 |       console.log("○ No user table found");
  260 |     }
  261 | 
  262 |     // Test navigation links
  263 |     const navLinks = await page.locator("nav a, aside a").count();
  264 |     console.log(`Navigation links found: ${navLinks}`);
  265 |   });
  266 | 
  267 |   test("4. Admin - Logout", async ({ page }) => {
  268 |     await login(page, CREDENTIALS.admin.email, CREDENTIALS.admin.password);
  269 | 
  270 |     console.log("\n--- Admin Logout Test ---");
  271 |     const logoutSuccess = await logout(page);
  272 |     console.log(`Logout successful: ${logoutSuccess}`);
  273 |     expect(page.url()).toContain("/login");
  274 |   });
  275 | 
  276 |   // ============================================================================
  277 |   // MENTOR TESTS
  278 |   // ============================================================================
  279 | 
  280 |   test("5. Mentor - Login and Dashboard", async ({ page }) => {
  281 |     console.log("\n" + "=".repeat(60));
  282 |     console.log("MENTOR ACCOUNT TESTING");
  283 |     console.log("=".repeat(60));
  284 | 
  285 |     const loginResult = await login(page, CREDENTIALS.mentor.email, CREDENTIALS.mentor.password);
  286 |     console.log(`\nLogin Time: ${loginResult.duration}ms`);
  287 |     expect(loginResult.success).toBeTruthy();
```