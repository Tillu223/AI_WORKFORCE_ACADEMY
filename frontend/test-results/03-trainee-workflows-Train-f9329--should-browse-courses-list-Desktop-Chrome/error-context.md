# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 03-trainee-workflows.spec.ts >> Trainee Workflows >> should browse courses list
- Location: e2e\tests\03-trainee-workflows.spec.ts:107:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  29  |   test('should navigate trainee dashboard', async ({ page }) => {
  30  |     const startTime = Date.now();
  31  | 
  32  |     if (!loginSucceeded) {
  33  |       workflowResults.push({
  34  |         testName: 'Trainee dashboard navigation',
  35  |         status: 'BLOCKED',
  36  |         duration: Date.now() - startTime,
  37  |         elementsFound: 0,
  38  |         error: 'Login failed - test user does not exist',
  39  |         timestamp: formatTimestamp(),
  40  |       });
  41  |       console.log(`\n=== Trainee Dashboard ===`);
  42  |       console.log(`BLOCKED: Test user login failed`);
  43  |       test.skip();
  44  |       return;
  45  |     }
  46  | 
  47  |     await page.goto('/trainee', { waitUntil: 'domcontentloaded' });
  48  | 
  49  |     const isOnDashboard = page.url().includes('/trainee');
  50  |     const elements = await discoverInteractiveElements(page);
  51  | 
  52  |     const browsePathsLink = page.locator('a:has-text("Browse Learning Paths"), a:has-text("Learning Paths")');
  53  |     const viewCoursesLink = page.locator('a:has-text("View All Courses"), a:has-text("Courses")');
  54  |     const assignmentsLink = page.locator('a:has-text("Assignments"), a:has-text("View Assignments")');
  55  | 
  56  |     const linksVisible = await Promise.all([
  57  |       browsePathsLink.first().isVisible().catch(() => false),
  58  |       viewCoursesLink.first().isVisible().catch(() => false),
  59  |       assignmentsLink.first().isVisible().catch(() => false),
  60  |     ]);
  61  | 
  62  |     workflowResults.push({
  63  |       testName: 'Trainee dashboard navigation',
  64  |       status: isOnDashboard ? 'PASS' : 'FAIL',
  65  |       duration: Date.now() - startTime,
  66  |       elementsFound: elements.length,
  67  |       timestamp: formatTimestamp(),
  68  |     });
  69  | 
  70  |     console.log(`\n=== Trainee Dashboard ===`);
  71  |     console.log(`URL: ${page.url()}`);
  72  |     console.log(`Interactive elements: ${elements.length}`);
  73  |     console.log(`Navigation links visible: ${linksVisible.filter(Boolean).length}/3`);
  74  | 
  75  |     expect(isOnDashboard).toBeTruthy();
  76  |   });
  77  | 
  78  |   test('should browse learning paths list', async ({ page }) => {
  79  |     const startTime = Date.now();
  80  | 
  81  |     await page.goto('/trainee/learning-paths', { waitUntil: 'domcontentloaded' });
  82  | 
  83  |     const isOnPage = page.url().includes('/trainee/learning-paths');
  84  |     const elements = await discoverInteractiveElements(page);
  85  | 
  86  |     const searchInput = page.locator('input[type="text"], input[type="search"]').first();
  87  |     const pathCards = page.locator('[class*="card"], [class*="Card"]');
  88  | 
  89  |     const hasSearch = await searchInput.isVisible().catch(() => false);
  90  |     const cardCount = await pathCards.count().catch(() => 0);
  91  | 
  92  |     workflowResults.push({
  93  |       testName: 'Browse learning paths',
  94  |       status: isOnPage ? 'PASS' : 'FAIL',
  95  |       duration: Date.now() - startTime,
  96  |       elementsFound: elements.length,
  97  |       timestamp: formatTimestamp(),
  98  |     });
  99  | 
  100 |     console.log(`\n=== Learning Paths List ===`);
  101 |     console.log(`Search visible: ${hasSearch}`);
  102 |     console.log(`Cards found: ${cardCount}`);
  103 | 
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
> 129 |     expect(isOnPage).toBeTruthy();
      |                      ^ Error: expect(received).toBeTruthy()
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
  204 |     expect(isOnPage).toBeTruthy();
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
```