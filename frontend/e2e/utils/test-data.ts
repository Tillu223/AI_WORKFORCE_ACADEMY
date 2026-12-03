/**
 * Test data constants for E2E testing
 * Uses synthetic data - never real credentials
 */

export const TEST_USERS = {
  trainee: {
    email: 'qa.trainee@qatesting.com',
    password: 'TestPassword123!',
    role: 'trainee',
    fullName: 'QA Test Trainee',
  },
  mentor: {
    email: 'qa.mentor@qatesting.com',
    password: 'TestPassword123!',
    role: 'mentor',
    fullName: 'QA Test Mentor',
  },
  admin: {
    email: 'qa.admin@qatesting.com',
    password: 'TestPassword123!',
    role: 'admin',
    fullName: 'QA Test Admin',
  },
};

export const SYNTHETIC_DATA = {
  course: {
    title: 'QA Test Course 001',
    description: 'Synthetic test course for E2E testing',
    category: 'Testing',
  },
  learningPath: {
    title: 'QA Test Learning Path 001',
    description: 'Synthetic test learning path for E2E testing',
    difficulty: 'beginner',
  },
  assignment: {
    title: 'QA Test Assignment 001',
    description: 'Synthetic test assignment for E2E testing',
    submission: 'This is a synthetic test submission for QA purposes.',
  },
  assessment: {
    title: 'QA Test Assessment 001',
    description: 'Synthetic test assessment for E2E testing',
  },
  document: {
    name: 'synthetic_test_document.pdf',
    description: 'Test document for QA purposes',
  },
  chat: {
    message: 'This is a synthetic test message for QA purposes.',
  },
};

export const VIEWPORTS = {
  desktop: { width: 1920, height: 1080 },
  laptop: { width: 1366, height: 768 },
  tablet: { width: 768, height: 1024 },
  mobile: { width: 390, height: 844 },
};

export const ROUTES = {
  public: {
    login: '/login',
    home: '/',
  },
  trainee: {
    dashboard: '/trainee',
    learningPaths: '/trainee/learning-paths',
    courses: '/trainee/courses',
    assessments: '/trainee/assessments',
    assignments: '/trainee/assignments',
    myLearning: '/trainee/my-learning',
  },
  mentor: {
    dashboard: '/mentor',
    trainees: '/mentor/trainees',
    assignments: '/mentor/assignments',
    progress: '/mentor/progress',
    feedback: '/mentor/feedback',
    support: '/mentor/support',
  },
  admin: {
    dashboard: '/admin',
    users: '/admin/users',
    courses: '/admin/courses',
    learningPaths: '/admin/learning-paths',
    documents: '/admin/documents',
    analytics: '/admin/analytics',
    organizations: '/admin/organizations',
    mentors: '/admin/mentors',
  },
  shared: {
    chat: '/chat',
    profile: '/profile',
    settings: '/settings',
    dashboard: '/dashboard',
  },
};

export const STUB_BLOCKED_PAGES = [
  '/mentor/trainees',
  '/mentor/progress',
  '/mentor/feedback',
  '/mentor/support',
  '/admin/organizations',
  '/admin/mentors',
];

export const PARTIAL_STUB_PAGES = [
  '/admin/analytics',
];
