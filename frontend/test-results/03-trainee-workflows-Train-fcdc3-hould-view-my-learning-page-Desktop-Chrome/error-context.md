# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 03-trainee-workflows.spec.ts >> Trainee Workflows >> should view my-learning page
- Location: e2e\tests\03-trainee-workflows.spec.ts:182:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  104 |     expect(isOnPage).toBeTruthy();
  105 |   });
  106 | 
  107 |   test('should browse courses list', async ({ page }) => {
  108 |     const startTime = Date.now();
  109 | 
  110 |     await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });
  111 | 
  112 |     const isOnPage = page.url().includes('/trainee/courses');
  113 |     const elements = await discoverInteractiveElements(page);
  114 | 
  115 |     const courseCards = page.locator('[class*="card"], [class*="Card"]');
  116 |     const cardCount = await courseCards.count().catch(() => 0);
  117 | 
  118 |     workflowResults.push({
  119 |       testName: 'Browse courses',
  120 |       status: isOnPage ? 'PASS' : 'FAIL',
  121 |       duration: Date.now() - startTime,
  122 |       elementsFound: elements.length,
  123 |       timestamp: formatTimestamp(),
  124 |     });
  125 | 
  126 |     console.log(`\n=== Courses List ===`);
  127 |     console.log(`Course cards found: ${cardCount}`);
  128 | 
  129 |     expect(isOnPage).toBeTruthy();
  130 |   });
  131 | 
  132 |   test('should view assessments list', async ({ page }) => {
  133 |     const startTime = Date.now();
  134 | 
  135 |     await page.goto('/trainee/assessments', { waitUntil: 'domcontentloaded' });
  136 | 
  137 |     const isOnPage = page.url().includes('/trainee/assessments');
  138 |     const elements = await discoverInteractiveElements(page);
  139 | 
  140 |     const tabButtons = page.locator('button:has-text("Available"), button:has-text("Completed")');
  141 |     const tabCount = await tabButtons.count().catch(() => 0);
  142 | 
  143 |     workflowResults.push({
  144 |       testName: 'View assessments list',
  145 |       status: isOnPage ? 'PASS' : 'FAIL',
  146 |       duration: Date.now() - startTime,
  147 |       elementsFound: elements.length,
  148 |       timestamp: formatTimestamp(),
  149 |     });
  150 | 
  151 |     console.log(`\n=== Assessments List ===`);
  152 |     console.log(`Tab buttons: ${tabCount}`);
  153 | 
  154 |     expect(isOnPage).toBeTruthy();
  155 |   });
  156 | 
  157 |   test('should view assignments list', async ({ page }) => {
  158 |     const startTime = Date.now();
  159 | 
  160 |     await page.goto('/trainee/assignments', { waitUntil: 'domcontentloaded' });
  161 | 
  162 |     const isOnPage = page.url().includes('/trainee/assignments');
  163 |     const elements = await discoverInteractiveElements(page);
  164 | 
  165 |     const tabButtons = page.locator('button:has-text("Pending"), button:has-text("Submitted"), button:has-text("Graded")');
  166 |     const tabCount = await tabButtons.count().catch(() => 0);
  167 | 
  168 |     workflowResults.push({
  169 |       testName: 'View assignments list',
  170 |       status: isOnPage ? 'PASS' : 'FAIL',
  171 |       duration: Date.now() - startTime,
  172 |       elementsFound: elements.length,
  173 |       timestamp: formatTimestamp(),
  174 |     });
  175 | 
  176 |     console.log(`\n=== Assignments List ===`);
  177 |     console.log(`Tab buttons: ${tabCount}`);
  178 | 
  179 |     expect(isOnPage).toBeTruthy();
  180 |   });
  181 | 
  182 |   test('should view my-learning page', async ({ page }) => {
  183 |     const startTime = Date.now();
  184 | 
  185 |     await page.goto('/trainee/my-learning', { waitUntil: 'domcontentloaded' });
  186 | 
  187 |     const isOnPage = page.url().includes('/trainee/my-learning');
  188 |     const elements = await discoverInteractiveElements(page);
  189 | 
  190 |     const tabButtons = page.locator('button:has-text("Learning Paths"), button:has-text("Courses")');
  191 |     const tabCount = await tabButtons.count().catch(() => 0);
  192 | 
  193 |     workflowResults.push({
  194 |       testName: 'View my-learning page',
  195 |       status: isOnPage ? 'PASS' : 'FAIL',
  196 |       duration: Date.now() - startTime,
  197 |       elementsFound: elements.length,
  198 |       timestamp: formatTimestamp(),
  199 |     });
  200 | 
  201 |     console.log(`\n=== My Learning Page ===`);
  202 |     console.log(`Tab buttons: ${tabCount}`);
  203 | 
> 204 |     expect(isOnPage).toBeTruthy();
      |                      ^ Error: expect(received).toBeTruthy()
  205 |   });
  206 | 
  207 |   test('should navigate to course detail page', async ({ page }) => {
  208 |     const startTime = Date.now();
  209 | 
  210 |     await page.goto('/trainee/courses', { waitUntil: 'domcontentloaded' });
  211 | 
  212 |     const viewCourseLink = page.locator('a:has-text("View Course"), a[href*="/trainee/courses/"]').first();
  213 | 
  214 |     if (await viewCourseLink.isVisible({ timeout: 5000 }).catch(() => false)) {
  215 |       await viewCourseLink.click();
  216 |       await page.waitForURL(/\/trainee\/courses\/[^/]+/, { timeout: 10000 });
  217 | 
  218 |       const isOnDetailPage = page.url().match(/\/trainee\/courses\/[^/]+/);
  219 |       const elements = await discoverInteractiveElements(page);
  220 | 
  221 |       const backButton = page.locator('button:has-text("Back")');
  222 |       const moduleHeaders = page.locator('[class*="accordion"], [data-state]');
  223 | 
  224 |       workflowResults.push({
  225 |         testName: 'Navigate to course detail',
  226 |         status: isOnDetailPage ? 'PASS' : 'FAIL',
  227 |         duration: Date.now() - startTime,
  228 |         elementsFound: elements.length,
  229 |         timestamp: formatTimestamp(),
  230 |       });
  231 | 
  232 |       console.log(`\n=== Course Detail Page ===`);
  233 |       console.log(`URL: ${page.url()}`);
  234 |       console.log(`Back button: ${await backButton.isVisible().catch(() => false)}`);
  235 |       console.log(`Module headers: ${await moduleHeaders.count().catch(() => 0)}`);
  236 |     } else {
  237 |       workflowResults.push({
  238 |         testName: 'Navigate to course detail',
  239 |         status: 'SKIP',
  240 |         duration: Date.now() - startTime,
  241 |         elementsFound: 0,
  242 |         error: 'No courses available to view',
  243 |         timestamp: formatTimestamp(),
  244 |       });
  245 | 
  246 |       console.log(`\n=== Course Detail Page ===`);
  247 |       console.log(`SKIPPED: No courses available`);
  248 |     }
  249 |   });
  250 | 
  251 |   test('should navigate to assessment detail page', async ({ page }) => {
  252 |     const startTime = Date.now();
  253 | 
  254 |     await page.goto('/trainee/assessments', { waitUntil: 'domcontentloaded' });
  255 | 
  256 |     const viewAssessmentLink = page.locator('a:has-text("Start Quiz"), a[href*="/trainee/assessments/"]').first();
  257 | 
  258 |     if (await viewAssessmentLink.isVisible({ timeout: 5000 }).catch(() => false)) {
  259 |       await viewAssessmentLink.click();
  260 |       await page.waitForURL(/\/trainee\/assessments\/[^/]+/, { timeout: 10000 });
  261 | 
  262 |       const isOnDetailPage = page.url().match(/\/trainee\/assessments\/[^/]+/);
  263 |       const elements = await discoverInteractiveElements(page);
  264 | 
  265 |       const startQuizButton = page.locator('button:has-text("Start Quiz")');
  266 | 
  267 |       workflowResults.push({
  268 |         testName: 'Navigate to assessment detail',
  269 |         status: isOnDetailPage ? 'PASS' : 'FAIL',
  270 |         duration: Date.now() - startTime,
  271 |         elementsFound: elements.length,
  272 |         timestamp: formatTimestamp(),
  273 |       });
  274 | 
  275 |       console.log(`\n=== Assessment Detail Page ===`);
  276 |       console.log(`URL: ${page.url()}`);
  277 |       console.log(`Start Quiz button: ${await startQuizButton.isVisible().catch(() => false)}`);
  278 |     } else {
  279 |       workflowResults.push({
  280 |         testName: 'Navigate to assessment detail',
  281 |         status: 'SKIP',
  282 |         duration: Date.now() - startTime,
  283 |         elementsFound: 0,
  284 |         error: 'No assessments available',
  285 |         timestamp: formatTimestamp(),
  286 |       });
  287 | 
  288 |       console.log(`\n=== Assessment Detail Page ===`);
  289 |       console.log(`SKIPPED: No assessments available`);
  290 |     }
  291 |   });
  292 | 
  293 |   test('should navigate to assignment detail page', async ({ page }) => {
  294 |     const startTime = Date.now();
  295 | 
  296 |     await page.goto('/trainee/assignments', { waitUntil: 'domcontentloaded' });
  297 | 
  298 |     const viewAssignmentLink = page.locator('a:has-text("View Details"), a[href*="/trainee/assignments/"]').first();
  299 | 
  300 |     if (await viewAssignmentLink.isVisible({ timeout: 5000 }).catch(() => false)) {
  301 |       await viewAssignmentLink.click();
  302 |       await page.waitForURL(/\/trainee\/assignments\/[^/]+/, { timeout: 10000 });
  303 | 
  304 |       const isOnDetailPage = page.url().match(/\/trainee\/assignments\/[^/]+/);
```