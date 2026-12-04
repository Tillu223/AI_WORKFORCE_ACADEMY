# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 05-admin-workflows.spec.ts >> Admin Workflows >> should view documents management page
- Location: e2e\tests\05-admin-workflows.spec.ts:146:3

# Error details

```
Error: expect(received).toBeTruthy()

Received: false
```

# Test source

```ts
  69  |     const startTime = Date.now();
  70  | 
  71  |     await page.goto('/admin/users', { waitUntil: 'domcontentloaded' });
  72  | 
  73  |     const isOnPage = page.url().includes('/admin/users');
  74  |     const elements = await discoverInteractiveElements(page);
  75  | 
  76  |     const userTable = page.locator('table, [class*="table"]');
  77  |     const hasTable = await userTable.isVisible().catch(() => false);
  78  | 
  79  |     workflowResults.push({
  80  |       testName: 'View users management',
  81  |       status: isOnPage ? 'PASS' : 'FAIL',
  82  |       duration: Date.now() - startTime,
  83  |       elementsFound: elements.length,
  84  |       timestamp: formatTimestamp(),
  85  |     });
  86  | 
  87  |     console.log(`\n=== Users Management ===`);
  88  |     console.log(`URL: ${page.url()}`);
  89  |     console.log(`Has user table: ${hasTable}`);
  90  | 
  91  |     expect(isOnPage).toBeTruthy();
  92  |   });
  93  | 
  94  |   test('should view courses management page', async ({ page }) => {
  95  |     const startTime = Date.now();
  96  | 
  97  |     await page.goto('/admin/courses', { waitUntil: 'domcontentloaded' });
  98  | 
  99  |     const isOnPage = page.url().includes('/admin/courses');
  100 |     const elements = await discoverInteractiveElements(page);
  101 | 
  102 |     const createButton = page.locator('button:has-text("Create"), button:has-text("Add"), button:has-text("New")');
  103 |     const hasCreate = await createButton.first().isVisible().catch(() => false);
  104 | 
  105 |     workflowResults.push({
  106 |       testName: 'View courses management',
  107 |       status: isOnPage ? 'PASS' : 'FAIL',
  108 |       duration: Date.now() - startTime,
  109 |       elementsFound: elements.length,
  110 |       timestamp: formatTimestamp(),
  111 |     });
  112 | 
  113 |     console.log(`\n=== Courses Management ===`);
  114 |     console.log(`URL: ${page.url()}`);
  115 |     console.log(`Has create button: ${hasCreate}`);
  116 | 
  117 |     expect(isOnPage).toBeTruthy();
  118 |   });
  119 | 
  120 |   test('should view learning paths management page', async ({ page }) => {
  121 |     const startTime = Date.now();
  122 | 
  123 |     await page.goto('/admin/learning-paths', { waitUntil: 'domcontentloaded' });
  124 | 
  125 |     const isOnPage = page.url().includes('/admin/learning-paths');
  126 |     const elements = await discoverInteractiveElements(page);
  127 | 
  128 |     const createButton = page.locator('button:has-text("Create"), button:has-text("Add"), button:has-text("New")');
  129 |     const hasCreate = await createButton.first().isVisible().catch(() => false);
  130 | 
  131 |     workflowResults.push({
  132 |       testName: 'View learning paths management',
  133 |       status: isOnPage ? 'PASS' : 'FAIL',
  134 |       duration: Date.now() - startTime,
  135 |       elementsFound: elements.length,
  136 |       timestamp: formatTimestamp(),
  137 |     });
  138 | 
  139 |     console.log(`\n=== Learning Paths Management ===`);
  140 |     console.log(`URL: ${page.url()}`);
  141 |     console.log(`Has create button: ${hasCreate}`);
  142 | 
  143 |     expect(isOnPage).toBeTruthy();
  144 |   });
  145 | 
  146 |   test('should view documents management page', async ({ page }) => {
  147 |     const startTime = Date.now();
  148 | 
  149 |     await page.goto('/admin/documents', { waitUntil: 'domcontentloaded' });
  150 | 
  151 |     const isOnPage = page.url().includes('/admin/documents');
  152 |     const elements = await discoverInteractiveElements(page);
  153 | 
  154 |     const uploadButton = page.locator('button:has-text("Upload"), input[type="file"]');
  155 |     const hasUpload = await uploadButton.first().isVisible().catch(() => false);
  156 | 
  157 |     workflowResults.push({
  158 |       testName: 'View documents management',
  159 |       status: isOnPage ? 'PASS' : 'FAIL',
  160 |       duration: Date.now() - startTime,
  161 |       elementsFound: elements.length,
  162 |       timestamp: formatTimestamp(),
  163 |     });
  164 | 
  165 |     console.log(`\n=== Documents Management ===`);
  166 |     console.log(`URL: ${page.url()}`);
  167 |     console.log(`Has upload: ${hasUpload}`);
  168 | 
> 169 |     expect(isOnPage).toBeTruthy();
      |                      ^ Error: expect(received).toBeTruthy()
  170 |   });
  171 | 
  172 |   test('should view analytics page (partial stub)', async ({ page }) => {
  173 |     const startTime = Date.now();
  174 |     const route = '/admin/analytics';
  175 | 
  176 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  177 | 
  178 |     const isOnPage = page.url().includes('/admin/analytics');
  179 |     const elements = await discoverInteractiveElements(page);
  180 | 
  181 |     const isPartialStub = PARTIAL_STUB_PAGES.includes(route);
  182 | 
  183 |     workflowResults.push({
  184 |       testName: 'View analytics page',
  185 |       status: isOnPage ? 'PARTIAL' : 'FAIL',
  186 |       duration: Date.now() - startTime,
  187 |       elementsFound: elements.length,
  188 |       error: isPartialStub ? 'Returns empty/placeholder data' : undefined,
  189 |       timestamp: formatTimestamp(),
  190 |     });
  191 | 
  192 |     console.log(`\n=== Analytics Page (Partial Stub) ===`);
  193 |     console.log(`URL: ${page.url()}`);
  194 |     console.log(`Is partial stub: ${isPartialStub}`);
  195 | 
  196 |     expect(isOnPage).toBeTruthy();
  197 |   });
  198 | 
  199 |   test('should handle organizations page (stub-blocked)', async ({ page }) => {
  200 |     const startTime = Date.now();
  201 |     const route = '/admin/organizations';
  202 | 
  203 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  204 | 
  205 |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  206 | 
  207 |     workflowResults.push({
  208 |       testName: 'Organizations page (stub-blocked)',
  209 |       status: 'EXPECTED_FAIL',
  210 |       duration: Date.now() - startTime,
  211 |       elementsFound: 0,
  212 |       error: 'Service method not implemented',
  213 |       timestamp: formatTimestamp(),
  214 |     });
  215 | 
  216 |     console.log(`\n=== Organizations Page (STUB-BLOCKED) ===`);
  217 |     console.log(`Route: ${route}`);
  218 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  219 | 
  220 |     expect(isStubBlocked).toBeTruthy();
  221 |   });
  222 | 
  223 |   test('should handle mentors page (stub-blocked)', async ({ page }) => {
  224 |     const startTime = Date.now();
  225 |     const route = '/admin/mentors';
  226 | 
  227 |     await page.goto(route, { waitUntil: 'domcontentloaded' });
  228 | 
  229 |     const isStubBlocked = STUB_BLOCKED_PAGES.includes(route);
  230 | 
  231 |     workflowResults.push({
  232 |       testName: 'Mentors page (stub-blocked)',
  233 |       status: 'EXPECTED_FAIL',
  234 |       duration: Date.now() - startTime,
  235 |       elementsFound: 0,
  236 |       error: 'Service method not implemented',
  237 |       timestamp: formatTimestamp(),
  238 |     });
  239 | 
  240 |     console.log(`\n=== Mentors Page (STUB-BLOCKED) ===`);
  241 |     console.log(`Route: ${route}`);
  242 |     console.log(`Expected to be stub-blocked: ${isStubBlocked}`);
  243 | 
  244 |     expect(isStubBlocked).toBeTruthy();
  245 |   });
  246 | });
  247 | 
  248 | test.afterAll(() => {
  249 |   console.log('\n\n========================================');
  250 |   console.log('ADMIN WORKFLOW TEST SUMMARY');
  251 |   console.log('========================================');
  252 | 
  253 |   const passed = workflowResults.filter(r => r.status === 'PASS').length;
  254 |   const partial = workflowResults.filter(r => r.status === 'PARTIAL').length;
  255 |   const failed = workflowResults.filter(r => r.status === 'FAIL').length;
  256 |   const expectedFail = workflowResults.filter(r => r.status === 'EXPECTED_FAIL').length;
  257 |   const blocked = workflowResults.filter(r => r.status === 'BLOCKED').length;
  258 | 
  259 |   console.log(`\nTotal Tests: ${workflowResults.length}`);
  260 |   console.log(`  - Passed: ${passed}`);
  261 |   console.log(`  - Partial: ${partial}`);
  262 |   console.log(`  - Failed: ${failed}`);
  263 |   console.log(`  - Expected Fail (stub): ${expectedFail}`);
  264 |   console.log(`  - Blocked: ${blocked}`);
  265 | 
  266 |   console.log('\n----------------------------------------');
  267 |   for (const result of workflowResults) {
  268 |     const statusIcon = {
  269 |       PASS: '[PASS]',
```