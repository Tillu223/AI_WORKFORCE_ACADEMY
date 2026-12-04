import { test as base } from '@playwright/test';
import { SYNTHETIC_DATA, TEST_USERS, ROUTES } from '../utils/test-data';

export interface TestDataFixtures {
  testData: typeof SYNTHETIC_DATA & typeof TEST_USERS & typeof ROUTES;
  generateUniqueId: (prefix: string) => string;
  generateTestEmail: (prefix: string) => string;
  generateCourseData: (overrides?: Partial<typeof SYNTHETIC_DATA.course>) => typeof SYNTHETIC_DATA.course;
  generateLearningPathData: (
    overrides?: Partial<typeof SYNTHETIC_DATA.learningPath>
  ) => typeof SYNTHETIC_DATA.learningPath;
}

export const test = base.extend<TestDataFixtures>({
  testData: async ({}, use) => {
    await use({
      ...SYNTHETIC_DATA,
      ...TEST_USERS,
      ...ROUTES,
    });
  },

  generateUniqueId: async ({}, use) => {
    await use((prefix: string) => {
      const timestamp = Date.now();
      const random = Math.random().toString(36).substring(7);
      return `${prefix}_${timestamp}_${random}`;
    });
  },

  generateTestEmail: async ({}, use) => {
    await use((prefix: string) => {
      const timestamp = Date.now();
      const random = Math.random().toString(36).substring(7);
      return `${prefix}+${timestamp}+${random}@qatesting.com`;
    });
  },

  generateCourseData: async ({}, use) => {
    await use((overrides) => ({
      title: `QA Test Course ${Date.now()}`,
      description: 'Synthetic test course for E2E testing',
      category: 'Testing',
      ...overrides,
    }));
  },

  generateLearningPathData: async ({}, use) => {
    await use((overrides) => ({
      title: `QA Test Learning Path ${Date.now()}`,
      description: 'Synthetic test learning path for E2E testing',
      difficulty: 'beginner',
      ...overrides,
    }));
  },
});

export { expect } from '@playwright/test';
