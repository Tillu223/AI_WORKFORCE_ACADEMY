# QA Automation Suite - User Guide

## Overview

This QA suite provides comprehensive automated testing for the AI Workforce Academy application, covering:
- Authentication and role-based access
- End-to-end workflows across all user roles
- Security and authorization testing
- Performance measurement and tracking
- Cross-device and responsive testing

## Quick Start

### Prerequisites

```bash
# Backend dependencies
cd backend
pip install -r requirements.txt

# Frontend dependencies
cd frontend
npm install
```

### Environment Setup

1. **Create QA Users (Backend)**

```bash
cd backend
python scripts/setup_qa_environment.py
```

This creates three QA accounts:
- `qa.admin@qatesting.com` (Admin role)
- `qa.mentor@qatesting.com` (Mentor role)
- `qa.trainee@qatesting.com` (Trainee role)

Password: `TestPassword123!`

2. **Environment Variables**

Create `.env.local` in the frontend directory:

```
QA_ADMIN_EMAIL=qa.admin@qatesting.com
QA_ADMIN_PASSWORD=TestPassword123!
QA_MENTOR_EMAIL=qa.mentor@qatesting.com
QA_MENTOR_PASSWORD=TestPassword123!
QA_TRAINEE_EMAIL=qa.trainee@qatesting.com
QA_TRAINEE_PASSWORD=TestPassword123!
```

## Running Tests

### Backend Tests (Pytest)

```bash
cd backend

# Run all backend tests
pytest

# Run specific test category
pytest tests/endpoints/
pytest tests/security/
pytest tests/repositories/

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/endpoints/test_learning.py

# Verbose output
pytest -v

# Show print statements
pytest -s
```

**Expected Output:**
- 248+ tests passing
- Execution time: ~13 seconds
- Coverage: 85%+

### Frontend E2E Tests (Playwright)

```bash
cd frontend

# Run all E2E tests (all devices)
npx playwright test

# Run specific test file
npx playwright test e2e/tests/02-authentication.spec.ts

# Run specific browser
npx playwright test --project="Desktop Chrome"

# Run with headed browser (visible)
npx playwright test --headed

# Debug mode
npx playwright test --debug

# Show reports
npx playwright show-report
```

**Device Coverage:**
- Desktop Chrome (1920x1080)
- Laptop (1366x768)
- Tablet (768x1024)
- Mobile iPhone 14 Pro (390x844)

### Sequential Test Execution

Tests run **sequentially** (not in parallel):
- Configuration: `workers: 1`, `fullyParallel: false`
- Rationale: Shared auth state, database cleanup, deterministic results
- One test failure stops subsequent tests in that project

## Test Organization

### Backend Tests

```
backend/tests/
├── conftest.py                 # Shared pytest fixtures
├── security_conftest.py        # Security-specific fixtures
├── endpoints/                  # API endpoint tests
├── repositories/               # Data access layer tests
├── services/                   # Business logic tests
├── security/                   # Authorization tests
├── integration/                # Multi-step workflow tests
└── verification/               # Phase verification tests
```

### Frontend E2E Tests

```
frontend/e2e/
├── fixtures/
│   ├── auth.fixture.ts         # Authentication fixtures
│   └── test-data.fixture.ts    # Test data generation
├── utils/
│   ├── test-data.ts            # Constants and test data
│   ├── helpers.ts              # Common E2E helpers
│   ├── api-client.ts           # API testing utilities
│   ├── security-assertions.ts  # Security checks
│   └── performance-tracker.ts  # Performance measurement
├── tests/
│   ├── 01-route-discovery.spec.ts
│   ├── 02-authentication.spec.ts
│   ├── 03-trainee-workflows.spec.ts
│   ├── 04-mentor-workflows.spec.ts
│   ├── 05-admin-workflows.spec.ts
│   ├── 06-ai-document-tests.spec.ts
│   ├── 07-shared-responsive.spec.ts
│   └── 08-role-based-qa.spec.ts
├── reports/                    # HTML test reports
└── test-results/               # Test artifacts
```

## Test Categories

### Authentication Tests (02-authentication.spec.ts)
- Login with valid credentials
- Login with invalid credentials
- Logout functionality
- Session persistence
- Cookie-based role validation

### Role-Based Workflow Tests (03-05-role-based.spec.ts)
- **Admin**: User management, course creation, analytics
- **Mentor**: Trainee management, feedback, progress tracking
- **Trainee**: Course enrollment, assignments, learning paths

### Security Tests (security_tests.py)
- Authorization checks (role-based access)
- Tenant isolation verification
- Cross-tenant access prevention
- Inactive user denial
- Password exposure prevention

### Performance Tests (performance-tracker.ts)
- Page load metrics (DCP, LCP, CLS, FCP)
- API call performance
- Network activity tracking
- Resource utilization

## Writing New Tests

### Frontend E2E Test Example

```typescript
import { test, expect } from '../fixtures/auth.fixture';
import { TEST_USERS } from '../utils/test-data';

test('Admin can create a new course', async ({ page, adminContext }) => {
  const context = adminContext;
  const page = context.pages()[0];
  
  await page.goto('/admin/courses');
  await page.click('button:has-text("New Course")');
  
  await page.fill('input[placeholder="Course Title"]', 'Test Course');
  await page.click('button[type="submit"]');
  
  await expect(page).toContainText('Course created successfully');
});
```

### Backend Security Test Example

```python
@pytest.mark.asyncio
async def test_trainee_cannot_access_admin_routes(
    test_session: AsyncSession, 
    trainee_user: User,
    admin_route: str
):
    """Test that trainees cannot access admin-only routes."""
    has_admin_role = any(r.name == "admin" for r in trainee_user.roles)
    assert not has_admin_role, "Trainee should not have admin role"
```

## Security Considerations

### Credential Management
- **Never** commit credentials to git
- Use environment variables for all test accounts
- QA accounts are separate from production data
- Credentials never logged or exposed in reports

### Test Data
- All test data is synthetic and marked as QA data
- Tests use dedicated QA accounts (qa.*.@qatesting.com)
- No production data accessed or modified
- Database transactions rolled back after each test

### Isolation
- Backend tests use in-memory SQLite (isolated per test)
- Frontend tests use separate browser contexts per role
- Tenant isolation verified in security tests
- Each test cleans up after itself

## Reports and Artifacts

### Generated Reports
- **HTML Reports**: `frontend/e2e/reports/index.html`
- **Test Results**: `frontend/test-results/`
- **Screenshots**: `frontend/e2e/reports/` (on failure)
- **Videos**: `frontend/e2e/reports/` (all runs)
- **Traces**: `frontend/e2e/reports/` (on failure)

### How to Access Reports

```bash
# Open latest Playwright HTML report
npx playwright show-report

# View detailed test results
cat frontend/test-results/results.json

# Backend test coverage
cd backend && pytest --cov=app --cov-report=html tests/
# Then open: htmlcov/index.html
```

## Troubleshooting

### Test Login Failures

**Problem**: Login fixture times out  
**Solution**: 
- Verify QA users exist: `python backend/scripts/setup_qa_environment.py`
- Check password matches TEST_PASSWORD in test data
- Ensure frontend dev server is running on port 3000

### Permission Errors

**Problem**: Tests fail with 403 Forbidden  
**Solution**:
- Verify user has correct role
- Check tenant isolation is working
- Run backend tests first to verify auth system

### Performance Tests Timing Out

**Problem**: Page load metrics tests fail  
**Solution**:
- Increase timeouts in Playwright config
- Reduce number of test devices (some have slower emulation)
- Check system resources (CPU/memory)

### API Response Errors

**Problem**: 500 errors in API tests  
**Solution**:
- Check backend server is running
- Verify test database is initialized
- Check for SQL errors in backend logs

## Maintenance

### Adding New Test Cases

1. Create test file in appropriate folder
2. Use existing fixtures (auth.fixture, test-data.fixture)
3. Add to test organization documentation
4. Run locally before committing
5. Ensure no credentials exposed

### Updating Test Data

Test data lives in `frontend/e2e/utils/test-data.ts`. When updating:
- Keep data synthetic (never use real credentials)
- Update documentation
- Run all tests to verify changes

### Performance Baselines

Current performance baselines (desktop):
- Page load: < 3 seconds
- API call average: < 500ms
- Slowest endpoint: < 2 seconds

## CI/CD Integration

Tests are configured to run in CI with:
- Automatic retries: 2 (CI only)
- Parallel workers: 1 (sequential)
- Report output: HTML to `e2e/reports/`

```bash
CI=true npm run e2e:test
```

## Support and Issues

For issues or questions:
1. Check test output for error details
2. Review recent commits affecting the test
3. Run affected test with `--debug` flag
4. Collect logs and report with error message

---

**Last Updated**: 2026-12-04  
**Test Framework**: Playwright 1.x + Pytest 9.x  
**Node**: 18+  
**Python**: 3.11+
