# Phase 7: Frontend Development Planning Document

**AI Workforce Academy - Next.js Frontend Implementation Plan**

---

## 1. Existing Repository Structure

```
ai-workforce-academy/
├── backend/                      # FastAPI Backend (COMPLETE)
│   ├── app/
│   │   ├── api/v1/endpoints/     # 52 API endpoints
│   │   │   ├── auth.py           # 4 endpoints
│   │   │   ├── users.py          # 4 endpoints
│   │   │   ├── learning.py       # 8 endpoints
│   │   │   ├── assessments.py    # 10 endpoints
│   │   │   ├── assignments.py    # 11 endpoints
│   │   │   ├── documents.py      # 9 endpoints
│   │   │   └── chat.py           # 6 endpoints
│   │   ├── auth/                 # JWT authentication
│   │   ├── models/               # SQLAlchemy models
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── services/             # Business logic
│   │   └── repositories/         # Data access layer
│   └── tests/                    # 177 passing tests
│
├── frontend/                     # Next.js Frontend (EMPTY - TO IMPLEMENT)
│   ├── src/
│   │   ├── app/                  # Empty - Next.js App Router
│   │   ├── components/           # Empty - Reusable components
│   │   ├── features/             # Empty - Feature modules
│   │   ├── hooks/                # Empty - Custom hooks
│   │   ├── lib/                  # Empty - Utilities
│   │   ├── services/             # Empty - API clients
│   │   ├── styles/               # Empty - Global styles
│   │   └── types/                # Empty - TypeScript types
│   ├── package.json              # Dependencies defined
│   ├── tsconfig.json             # TypeScript config
│   ├── next.config.ts            # Next.js config
│   └── README.md                 # Documentation
│
├── teams-app/                    # Microsoft Teams (Phase 9)
└── docs/                         # Documentation
```

---

## 2. Recommended Frontend Folder Structure

```
frontend/src/
├── app/                          # Next.js App Router
│   ├── (auth)/                   # Auth route group (no layout)
│   │   ├── login/
│   │   │   └── page.tsx
│   │   ├── register/
│   │   │   └── page.tsx
│   │   └── layout.tsx            # Auth-specific layout
│   │
│   ├── (dashboard)/              # Protected dashboard group
│   │   ├── trainee/              # Trainee dashboard
│   │   │   ├── page.tsx          # Dashboard home
│   │   │   ├── courses/
│   │   │   │   └── page.tsx
│   │   │   ├── assessments/
│   │   │   │   └── page.tsx
│   │   │   ├── assignments/
│   │   │   │   └── page.tsx
│   │   │   └── progress/
│   │   │       └── page.tsx
│   │   │
│   │   ├── mentor/               # Mentor dashboard
│   │   │   ├── page.tsx          # Dashboard home
│   │   │   ├── trainees/
│   │   │   │   └── page.tsx
│   │   │   ├── courses/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── assignments/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   └── analytics/
│   │   │       └── page.tsx
│   │   │
│   │   ├── admin/                # Admin dashboard
│   │   │   ├── page.tsx          # Dashboard home
│   │   │   ├── users/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── tenants/
│   │   │   │   └── page.tsx
│   │   │   ├── content/
│   │   │   │   └── page.tsx
│   │   │   ├── documents/
│   │   │   │   └── page.tsx
│   │   │   └── analytics/
│   │   │       └── page.tsx
│   │   │
│   │   ├── chat/                 # AI Chat (all roles)
│   │   │   ├── page.tsx
│   │   │   └── [sessionId]/
│   │   │       └── page.tsx
│   │   │
│   │   └── layout.tsx            # Dashboard layout with sidebar
│   │
│   ├── layout.tsx                # Root layout
│   ├── page.tsx                  # Landing page
│   ├── not-found.tsx             # 404 page
│   └── error.tsx                 # Error boundary
│
├── components/
│   ├── ui/                       # Primitive UI components
│   │   ├── Button.tsx
│   │   ├── Input.tsx
│   │   ├── Card.tsx
│   │   ├── Modal.tsx
│   │   ├── Table.tsx
│   │   ├── Badge.tsx
│   │   ├── Avatar.tsx
│   │   ├── Progress.tsx
│   │   ├── Tabs.tsx
│   │   ├── Select.tsx
│   │   ├── Toast.tsx
│   │   └── index.ts
│   │
│   ├── layout/                   # Layout components
│   │   ├── Header.tsx
│   │   ├── Sidebar.tsx
│   │   ├── Footer.tsx
│   │   ├── Navigation.tsx
│   │   └── MobileNav.tsx
│   │
│   └── shared/                   # Shared business components
│       ├── CourseCard.tsx
│       ├── AssessmentCard.tsx
│       ├── UserAvatar.tsx
│       ├── ProgressTracker.tsx
│       ├── StatCard.tsx
│       └── DataTable.tsx
│
├── features/                     # Feature-specific modules
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   ├── RegisterForm.tsx
│   │   └── AuthProvider.tsx
│   │
│   ├── chat/
│   │   ├── ChatInterface.tsx
│   │   ├── MessageList.tsx
│   │   ├── MessageInput.tsx
│   │   ├── ChatSidebar.tsx
│   │   └── SourceDocuments.tsx
│   │
│   ├── courses/
│   │   ├── CourseList.tsx
│   │   ├── CourseDetail.tsx
│   │   ├── LessonViewer.tsx
│   │   └── CourseProgress.tsx
│   │
│   ├── assessments/
│   │   ├── AssessmentList.tsx
│   │   ├── AssessmentTaker.tsx
│   │   ├── QuestionRenderer.tsx
│   │   └── ResultsView.tsx
│   │
│   ├── assignments/
│   │   ├── AssignmentList.tsx
│   │   ├── AssignmentSubmit.tsx
│   │   ├── GradingPanel.tsx
│   │   └── SubmissionView.tsx
│   │
│   └── documents/
│       ├── DocumentUpload.tsx
│       ├── DocumentList.tsx
│       └── DocumentSearch.tsx
│
├── hooks/                        # Custom React hooks
│   ├── useAuth.ts
│   ├── useUser.ts
│   ├── useCourses.ts
│   ├── useAssessments.ts
│   ├── useAssignments.ts
│   ├── useChat.ts
│   ├── useDocuments.ts
│   ├── useLocalStorage.ts
│   └── useDebounce.ts
│
├── lib/                          # Utilities and helpers
│   ├── api.ts                    # API client wrapper
│   ├── auth.ts                   # Auth utilities
│   ├── constants.ts              # App constants
│   ├── utils.ts                  # General utilities
│   ├── validators.ts             # Form validators
│   └── formatters.ts             # Date/number formatters
│
├── services/                     # API service clients
│   ├── authService.ts
│   ├── userService.ts
│   ├── courseService.ts
│   ├── assessmentService.ts
│   ├── assignmentService.ts
│   ├── chatService.ts
│   ├── documentService.ts
│   └── index.ts
│
├── types/                        # TypeScript types
│   ├── auth.ts
│   ├── user.ts
│   ├── course.ts
│   ├── assessment.ts
│   ├── assignment.ts
│   ├── chat.ts
│   ├── document.ts
│   └── api.ts
│
├── styles/
│   └── globals.css               # Tailwind + global styles
│
└── middleware.ts                 # Auth middleware
```

---

## 3. Existing Backend API Mapping

### Authentication Endpoints (4)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| POST | `/api/v1/auth/register` | Register new user | Register page |
| POST | `/api/v1/auth/login` | Login, returns JWT | Login page |
| POST | `/api/v1/auth/refresh` | Refresh access token | Token refresh hook |
| POST | `/api/v1/auth/logout` | Logout (client-side) | Logout action |

**Response Schema (Login):**
```typescript
interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}
```

### User Management Endpoints (4)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| GET | `/api/v1/users/{user_id}` | Get user details | Profile page |
| GET | `/api/v1/users?tenant_id=` | List users by tenant | Admin user list |
| PUT | `/api/v1/users/{user_id}` | Update user | Profile edit |
| DELETE | `/api/v1/users/{user_id}` | Delete user | Admin user mgmt |

### Learning Paths & Courses Endpoints (8)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| GET | `/api/v1/learning-paths?tenant_id=` | List learning paths | Course catalog |
| POST | `/api/v1/learning-paths?tenant_id=` | Create learning path | Mentor/Admin |
| GET | `/api/v1/learning-paths/{id}` | Get learning path details | Path detail page |
| PUT | `/api/v1/learning-paths/{id}` | Update learning path | Edit path |
| DELETE | `/api/v1/learning-paths/{id}` | Delete learning path | Admin delete |
| POST | `/api/v1/learning-paths/{id}/enroll?user_id=` | Enroll user | Trainee enrollment |
| GET | `/api/v1/courses?tenant_id=` | List courses | Course catalog |
| POST | `/api/v1/courses?tenant_id=` | Create course | Mentor/Admin |

### Assessment Endpoints (10)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| GET | `/api/v1/assessments?course_id=` | List assessments | Assessment list |
| POST | `/api/v1/assessments` | Create assessment | Mentor create |
| GET | `/api/v1/assessments/{id}` | Get assessment details | Assessment view |
| PUT | `/api/v1/assessments/{id}` | Update assessment | Edit assessment |
| DELETE | `/api/v1/assessments/{id}` | Delete assessment | Admin delete |
| POST | `/api/v1/assessments/{id}/start?user_id=` | Start attempt | Trainee start |
| POST | `/api/v1/assessments/{id}/submit` | Submit answers | Trainee submit |
| GET | `/api/v1/assessments/{id}/results?user_id=` | Get results | Results view |
| POST | `/api/v1/assessments/{id}/publish` | Publish assessment | Mentor publish |
| POST | `/api/v1/assessments/{id}/questions` | Add question | Mentor add Q |

### Assignment Endpoints (11)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| GET | `/api/v1/assignments?tenant_id=` | List assignments | Assignment list |
| POST | `/api/v1/assignments?tenant_id=&created_by=` | Create assignment | Mentor create |
| GET | `/api/v1/assignments/{id}` | Get assignment details | Assignment view |
| PUT | `/api/v1/assignments/{id}` | Update assignment | Edit assignment |
| DELETE | `/api/v1/assignments/{id}` | Delete assignment | Admin delete |
| POST | `/api/v1/assignments/{id}/publish` | Publish assignment | Mentor publish |
| POST | `/api/v1/assignments/{id}/assign?target_user_id=` | Assign to user | Mentor assign |
| POST | `/api/v1/assignments/{id}/submit` | Submit work | Trainee submit |
| GET | `/api/v1/assignments/{id}/submissions?tenant_id=` | Get submissions | Mentor view |
| POST | `/api/v1/assignments/{id}/grade/{user_id}` | Grade submission | Mentor grade |
| GET | `/api/v1/assignments/{id}/stats` | Get statistics | Analytics |

### Document & RAG Endpoints (9)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| GET | `/api/v1/documents?tenant_id=` | List documents | Document library |
| POST | `/api/v1/documents?tenant_id=&created_by=` | Upload document | Upload modal |
| GET | `/api/v1/documents/{id}?tenant_id=` | Get document | Document view |
| DELETE | `/api/v1/documents/{id}?tenant_id=` | Delete document | Admin delete |
| GET | `/api/v1/documents/{id}/chunks?tenant_id=` | Get chunks | Debug view |
| GET | `/api/v1/documents/{id}/embeddings?tenant_id=` | Get embeddings | Debug view |
| POST | `/api/v1/documents/search` | Semantic search | Search feature |
| POST | `/api/v1/documents/{id}/process?tenant_id=` | Process document | Auto on upload |
| GET | `/api/v1/documents/{id}/stats?tenant_id=` | Get stats | Document info |

### Chat & AI Coaching Endpoints (6)
| Method | Endpoint | Purpose | Frontend Usage |
|--------|----------|---------|----------------|
| POST | `/api/v1/chat/sessions?tenant_id=&user_id=` | Create session | Start chat |
| GET | `/api/v1/chat/sessions?tenant_id=&user_id=` | List sessions | Chat sidebar |
| GET | `/api/v1/chat/sessions/{id}` | Get session detail | Chat history |
| POST | `/api/v1/chat/sessions/{id}/messages?tenant_id=` | Send message | Chat input |
| DELETE | `/api/v1/chat/sessions/{id}?tenant_id=` | Close session | End chat |
| GET | `/api/v1/chat/stats?tenant_id=` | Get chat stats | Admin analytics |

---

## 4. Authentication Integration Plan

### JWT Token Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Authentication Flow                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. User Login                                                      │
│     ┌────────┐    POST /auth/login    ┌────────┐                   │
│     │ Client │ ──────────────────────▶│ Server │                   │
│     │        │◀────────────────────── │        │                   │
│     └────────┘  { access_token,       └────────┘                   │
│                   refresh_token }                                   │
│                                                                     │
│  2. Store Tokens                                                    │
│     - access_token → HTTP-only cookie (or localStorage)            │
│     - refresh_token → HTTP-only cookie (secure)                    │
│                                                                     │
│  3. API Requests                                                    │
│     ┌────────┐  Authorization: Bearer <token>  ┌────────┐          │
│     │ Client │ ──────────────────────────────▶ │ Server │          │
│     └────────┘                                 └────────┘          │
│                                                                     │
│  4. Token Refresh (when access_token expires)                      │
│     ┌────────┐    POST /auth/refresh    ┌────────┐                 │
│     │ Client │ ────────────────────────▶│ Server │                 │
│     │        │◀──────────────────────── │        │                 │
│     └────────┘  { new access_token }    └────────┘                 │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Implementation Strategy

1. **AuthContext Provider** (`src/features/auth/AuthProvider.tsx`)
   ```typescript
   interface AuthContextType {
     user: User | null;
     isAuthenticated: boolean;
     isLoading: boolean;
     login: (email: string, password: string) => Promise<void>;
     logout: () => void;
     register: (data: RegisterData) => Promise<void>;
   }
   ```

2. **Token Storage**
   - Store `access_token` in memory (React state) for XSS protection
   - Store `refresh_token` in HTTP-only cookie
   - Implement auto-refresh 5 minutes before expiry

3. **API Interceptor** (`src/lib/api.ts`)
   - Attach `Authorization: Bearer <token>` to all requests
   - Handle 401 responses → trigger token refresh
   - Queue failed requests during refresh

4. **Route Protection** (`src/middleware.ts`)
   - Check for valid token on protected routes
   - Redirect to login if unauthenticated
   - Redirect to appropriate dashboard based on role

---

## 5. Role-Based Routing Plan

### Role Definitions

| Role | Access Level | Dashboard | Capabilities |
|------|--------------|-----------|--------------|
| `trainee` | Basic | `/trainee` | View courses, take assessments, submit assignments, chat with AI |
| `instructor` / `mentor` | Elevated | `/mentor` | All trainee + create content, assign work, grade submissions |
| `admin` | Full | `/admin` | All mentor + user management, tenant config, system analytics |

### Route Access Matrix

| Route | Trainee | Mentor | Admin |
|-------|---------|--------|-------|
| `/login`, `/register` | ✓ (unauth) | ✓ (unauth) | ✓ (unauth) |
| `/trainee/*` | ✓ | ✓ | ✓ |
| `/mentor/*` | ✗ | ✓ | ✓ |
| `/admin/*` | ✗ | ✗ | ✓ |
| `/chat/*` | ✓ | ✓ | ✓ |

### Middleware Implementation

```typescript
// src/middleware.ts
const roleHierarchy = {
  admin: ['admin', 'mentor', 'trainee'],
  mentor: ['mentor', 'trainee'],
  trainee: ['trainee'],
};

const routeRoles: Record<string, string[]> = {
  '/trainee': ['trainee', 'mentor', 'admin'],
  '/mentor': ['mentor', 'admin'],
  '/admin': ['admin'],
  '/chat': ['trainee', 'mentor', 'admin'],
};
```

### Redirect Logic

```
┌──────────────────────────────────────────────────────────────┐
│                    Role-Based Redirects                       │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  User logs in                                                │
│       │                                                      │
│       ▼                                                      │
│  ┌─────────────┐                                            │
│  │ Check Role  │                                            │
│  └──────┬──────┘                                            │
│         │                                                    │
│    ┌────┼────┬─────────────┐                                │
│    ▼    ▼    ▼             ▼                                │
│ trainee mentor admin   multiple                              │
│    │    │    │             │                                │
│    ▼    ▼    ▼             ▼                                │
│ /trainee /mentor /admin  Highest                            │
│                          Priority                            │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 6. Dashboard Wireframe Descriptions

### 6.1 Trainee Dashboard (`/trainee`)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────────────────┐  ┌────────────────────────────────────┐  │
│  │      SIDEBAR             │  │           MAIN CONTENT              │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │  User Avatar     │    │  │  │  Welcome, {Name}! 👋           │ │  │
│  │  │  "John Doe"      │    │  │  │  Continue where you left off   │ │  │
│  │  │  Trainee         │    │  │  └────────────────────────────────┘ │  │
│  │  └──────────────────┘    │  │                                     │  │
│  │                          │  │  ┌──────────┐ ┌──────────┐ ┌──────┐ │  │
│  │  Navigation:             │  │  │ Courses  │ │Assessments│ │Chat  │ │  │
│  │  ○ Dashboard             │  │  │ Enrolled │ │ Pending  │ │Active│ │  │
│  │  ○ My Courses            │  │  │   3      │ │    2     │ │  1   │ │  │
│  │  ○ Assessments           │  │  └──────────┘ └──────────┘ └──────┘ │  │
│  │  ○ Assignments           │  │                                     │  │
│  │  ○ AI Chat               │  │  ┌────────────────────────────────┐ │  │
│  │  ○ My Progress           │  │  │  Current Course Progress       │ │  │
│  │                          │  │  │  ═══════════════░░░░░ 65%     │ │  │
│  │  ──────────────────      │  │  │  "Introduction to Python"      │ │  │
│  │  ○ Profile               │  │  │  Lesson 4 of 8                 │ │  │
│  │  ○ Settings              │  │  │  [Continue Learning →]         │ │  │
│  │  ○ Logout                │  │  └────────────────────────────────┘ │  │
│  │                          │  │                                     │  │
│  └──────────────────────────┘  │  ┌────────────────────────────────┐ │  │
│                                │  │  Upcoming Deadlines            │ │  │
│                                │  │  • Assignment 3 - Dec 10       │ │  │
│                                │  │  • Python Quiz - Dec 12        │ │  │
│                                │  └────────────────────────────────┘ │  │
│                                └────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

**Key Components:**
- Welcome banner with current progress
- Stat cards (enrolled courses, pending assessments, active chats)
- Current course progress bar with continue button
- Upcoming deadlines list
- Quick access to AI chat

### 6.2 Mentor Dashboard (`/mentor`)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────────────────┐  ┌────────────────────────────────────┐  │
│  │      SIDEBAR             │  │           MAIN CONTENT              │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │  User Avatar     │    │  │  │  Mentor Dashboard               │ │  │
│  │  │  "Jane Smith"    │    │  │  │  12 Active Trainees            │ │  │
│  │  │  Instructor      │    │  │  └────────────────────────────────┘ │  │
│  │  └──────────────────┘    │  │                                     │  │
│  │                          │  │  ┌──────────┐ ┌──────────┐ ┌──────┐ │  │
│  │  Navigation:             │  │  │ Pending  │ │ Courses  │ │Assess│ │  │
│  │  ○ Dashboard             │  │  │ Grades   │ │ Created  │ │ments │ │  │
│  │  ○ My Trainees           │  │  │   8      │ │    5     │ │  12  │ │  │
│  │  ○ Courses               │  │  └──────────┘ └──────────┘ └──────┘ │  │
│  │    ├ View All            │  │                                     │  │
│  │    └ Create New          │  │  ┌────────────────────────────────┐ │  │
│  │  ○ Assignments           │  │  │  Submissions Requiring Action  │ │  │
│  │    ├ View All            │  │  │  ┌──────────────────────────┐  │ │  │
│  │    └ Create New          │  │  │  │ John D. - Assignment 3   │  │ │  │
│  │  ○ Assessments           │  │  │  │ Submitted 2 hours ago    │  │ │  │
│  │  ○ Documents             │  │  │  │ [Grade] [View]           │  │ │  │
│  │  ○ Analytics             │  │  │  └──────────────────────────┘  │ │  │
│  │                          │  │  │  ┌──────────────────────────┐  │ │  │
│  │  ──────────────────      │  │  │  │ Alice M. - Quiz 2        │  │ │  │
│  │  ○ Profile               │  │  │  │ Completed - Score: 85%   │  │ │  │
│  │  ○ Settings              │  │  │  │ [Review] [Feedback]      │  │ │  │
│  │  ○ Logout                │  │  │  └──────────────────────────┘  │ │  │
│  │                          │  │  └────────────────────────────────┘ │  │
│  └──────────────────────────┘  │                                     │  │
│                                │  ┌────────────────────────────────┐ │  │
│                                │  │  Trainee Performance Overview  │ │  │
│                                │  │  [Chart: Avg scores over time] │ │  │
│                                │  └────────────────────────────────┘ │  │
│                                └────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

**Key Components:**
- Active trainee count
- Stat cards (pending grades, courses created, assessments)
- Submissions queue requiring grading/review
- Trainee performance analytics chart
- Quick create buttons for content

### 6.3 Admin Dashboard (`/admin`)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────────────────┐  ┌────────────────────────────────────┐  │
│  │      SIDEBAR             │  │           MAIN CONTENT              │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │  User Avatar     │    │  │  │  System Overview                │ │  │
│  │  │  "Admin User"    │    │  │  │  Tenant: Acme Corp              │ │  │
│  │  │  Administrator   │    │  │  └────────────────────────────────┘ │  │
│  │  └──────────────────┘    │  │                                     │  │
│  │                          │  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│  │  Navigation:             │  │  │ Users  │ │Courses │ │Documents│ │ Chats │
│  │  ○ Dashboard             │  │  │  124   │ │   15   │ │   48   │ │  256  │
│  │  ○ User Management       │  │  └────────┘ └────────┘ └────────┘ └────────┘
│  │    ├ All Users           │  │                                     │  │
│  │    ├ Create User         │  │  ┌───────────────────────────────┐  │  │
│  │    └ Roles & Permissions │  │  │  User Activity (7 days)       │  │  │
│  │  ○ Content Management    │  │  │  ╔══════════════════════════╗ │  │  │
│  │    ├ Courses             │  │  │  ║  [Area Chart]            ║ │  │  │
│  │    ├ Learning Paths      │  │  │  ║  Active Users Over Time  ║ │  │  │
│  │    └ Documents           │  │  │  ╚══════════════════════════╝ │  │  │
│  │  ○ System Analytics      │  │  └───────────────────────────────┘  │  │
│  │  ○ Chat Statistics       │  │                                     │  │
│  │  ○ AI Configuration      │  │  ┌───────────────────────────────┐  │  │
│  │                          │  │  │  Recent System Events         │  │  │
│  │  ──────────────────      │  │  │  • New user registered: Bob   │  │  │
│  │  ○ Tenant Settings       │  │  │  • Course published: ML 101   │  │  │
│  │  ○ Profile               │  │  │  • 15 chat sessions today     │  │  │
│  │  ○ Logout                │  │  └───────────────────────────────┘  │  │
│  │                          │  │                                     │  │
│  └──────────────────────────┘  └────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

**Key Components:**
- System-wide statistics (users, courses, documents, chats)
- User activity chart
- Recent system events log
- Quick access to management sections
- Tenant-level settings

### 6.4 AI Chat Interface (`/chat`)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────────────────┐  ┌────────────────────────────────────┐  │
│  │   CHAT SESSIONS          │  │        CHAT INTERFACE              │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │ [+ New Chat]     │    │  │  │  AI Coaching Assistant          │ │  │
│  │  └──────────────────┘    │  │  │  Context: Python Course         │ │  │
│  │                          │  │  └────────────────────────────────┘ │  │
│  │  Today                   │  │                                     │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │ Python Help      │    │  │  │  🤖 AI: How can I help you     │ │  │
│  │  │ 10:30 AM         │    │  │  │      with Python today?        │ │  │
│  │  └──────────────────┘    │  │  └────────────────────────────────┘ │  │
│  │  ┌──────────────────┐    │  │                                     │  │
│  │  │ SQL Debugging    │    │  │  ┌────────────────────────────────┐ │  │
│  │  │ 9:15 AM          │    │  │  │  👤 You: Can you explain       │ │  │
│  │  └──────────────────┘    │  │  │      list comprehensions?      │ │  │
│  │                          │  │  └────────────────────────────────┘ │  │
│  │  Yesterday               │  │                                     │  │
│  │  ┌──────────────────┐    │  │  ┌────────────────────────────────┐ │  │
│  │  │ Assignment Q's   │    │  │  │  🤖 AI: List comprehensions... │ │  │
│  │  │ 4:20 PM          │    │  │  │      [code examples]           │ │  │
│  │  └──────────────────┘    │  │  │                                │ │  │
│  │                          │  │  │  📚 Sources:                   │ │  │
│  │                          │  │  │  • Python Basics Ch. 5         │ │  │
│  │                          │  │  │  • Course: Intro to Python     │ │  │
│  │                          │  │  └────────────────────────────────┘ │  │
│  │                          │  │                                     │  │
│  │                          │  │  ┌────────────────────────────────┐ │  │
│  │                          │  │  │ Type your message...     [📎][▶]│ │  │
│  │                          │  │  └────────────────────────────────┘ │  │
│  └──────────────────────────┘  └────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

**Key Components:**
- Session list sidebar with history
- Message thread with user/AI distinction
- Source documents display (RAG results)
- Context indicator (current course/lesson)
- Input box with send button

---

## 7. Missing API Endpoints (To Add in Future)

The following endpoints are **recommended additions** to complete the frontend experience:

### User Profile & Preferences
| Endpoint | Purpose | Priority |
|----------|---------|----------|
| `GET /api/v1/users/me` | Get current user (from token) | High |
| `PUT /api/v1/users/me` | Update current user profile | High |
| `GET /api/v1/users/me/preferences` | Get user preferences | Medium |
| `PUT /api/v1/users/me/preferences` | Update preferences | Medium |

### Learning Progress
| Endpoint | Purpose | Priority |
|----------|---------|----------|
| `GET /api/v1/users/{id}/progress` | Get user's overall progress | High |
| `GET /api/v1/users/{id}/courses` | Get user's enrolled courses | High |
| `GET /api/v1/users/{id}/assessments` | Get user's assessment history | High |
| `GET /api/v1/users/{id}/assignments` | Get user's assignments | High |

### Dashboard Statistics
| Endpoint | Purpose | Priority |
|----------|---------|----------|
| `GET /api/v1/dashboard/trainee` | Trainee dashboard data | High |
| `GET /api/v1/dashboard/mentor` | Mentor dashboard data | High |
| `GET /api/v1/dashboard/admin` | Admin dashboard data | High |
| `GET /api/v1/analytics/overview` | System-wide analytics | Medium |

### Notifications (Future)
| Endpoint | Purpose | Priority |
|----------|---------|----------|
| `GET /api/v1/notifications` | List user notifications | Low |
| `PUT /api/v1/notifications/{id}/read` | Mark as read | Low |

**Note:** Most features can be implemented with existing endpoints. The above are quality-of-life improvements.

---

## 8. Frontend Dependencies to Install

### Core Dependencies (Already in package.json)
```json
{
  "react": "^19.0.0",
  "react-dom": "^19.0.0",
  "next": "^15.0.0",
  "typescript": "^5.3.0"
}
```

### Additional Dependencies to Add

```bash
# State Management & Data Fetching
npm install @tanstack/react-query axios zustand

# UI Components
npm install @headlessui/react @heroicons/react
npm install clsx tailwind-merge class-variance-authority

# Forms & Validation
npm install react-hook-form @hookform/resolvers zod

# Date & Time
npm install date-fns

# Charts (for analytics)
npm install recharts

# Markdown (for chat messages)
npm install react-markdown remark-gfm

# Code Highlighting (for chat code blocks)
npm install prism-react-renderer

# Dev Dependencies
npm install -D @types/node prettier-plugin-tailwindcss
```

### Updated package.json Dependencies Section

```json
{
  "dependencies": {
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "next": "^15.0.0",
    "typescript": "^5.3.0",
    "@tanstack/react-query": "^5.0.0",
    "axios": "^1.6.0",
    "zustand": "^4.4.0",
    "@headlessui/react": "^1.7.0",
    "@heroicons/react": "^2.1.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.2.0",
    "class-variance-authority": "^0.7.0",
    "react-hook-form": "^7.49.0",
    "@hookform/resolvers": "^3.3.0",
    "zod": "^3.22.0",
    "date-fns": "^3.0.0",
    "recharts": "^2.10.0",
    "react-markdown": "^9.0.0",
    "remark-gfm": "^4.0.0",
    "prism-react-renderer": "^2.3.0"
  }
}
```

---

## 9. Phase 7.1 Implementation Plan

### Phase 7.1: Frontend Foundation & Layout (First Sprint)

**Duration:** 2-3 days

**Goals:**
1. Set up project foundation with proper configuration
2. Implement core layout components
3. Create reusable UI component library
4. Set up API client and type definitions

---

### Task Breakdown

#### Task 1: Project Configuration (2-3 hours)
- [ ] Update `tailwind.config.ts` with custom theme
- [ ] Create `src/styles/globals.css` with base styles
- [ ] Update `tsconfig.json` with path aliases (`@/`)
- [ ] Create `.env.local` with API URL
- [ ] Set up `src/lib/constants.ts`

#### Task 2: Type Definitions (2-3 hours)
- [ ] Create `src/types/api.ts` - API response types
- [ ] Create `src/types/auth.ts` - Auth types
- [ ] Create `src/types/user.ts` - User types
- [ ] Create `src/types/course.ts` - Course/Learning path types
- [ ] Create `src/types/assessment.ts` - Assessment types
- [ ] Create `src/types/assignment.ts` - Assignment types
- [ ] Create `src/types/chat.ts` - Chat types
- [ ] Create `src/types/document.ts` - Document types

#### Task 3: API Client Setup (2-3 hours)
- [ ] Create `src/lib/api.ts` - Axios instance with interceptors
- [ ] Create `src/services/authService.ts`
- [ ] Create `src/services/userService.ts`
- [ ] Create `src/services/index.ts` - Service exports

#### Task 4: UI Components (4-5 hours)
- [ ] Create `src/components/ui/Button.tsx`
- [ ] Create `src/components/ui/Input.tsx`
- [ ] Create `src/components/ui/Card.tsx`
- [ ] Create `src/components/ui/Badge.tsx`
- [ ] Create `src/components/ui/Avatar.tsx`
- [ ] Create `src/components/ui/Progress.tsx`
- [ ] Create `src/components/ui/Modal.tsx`
- [ ] Create `src/components/ui/Select.tsx`
- [ ] Create `src/components/ui/index.ts`

#### Task 5: Layout Components (3-4 hours)
- [ ] Create `src/components/layout/Header.tsx`
- [ ] Create `src/components/layout/Sidebar.tsx`
- [ ] Create `src/components/layout/Navigation.tsx`
- [ ] Create `src/components/layout/MobileNav.tsx`
- [ ] Create `src/components/layout/Footer.tsx`

#### Task 6: App Shell & Routing (3-4 hours)
- [ ] Create `src/app/layout.tsx` - Root layout
- [ ] Create `src/app/page.tsx` - Landing page
- [ ] Create `src/app/(auth)/layout.tsx` - Auth layout
- [ ] Create `src/app/(auth)/login/page.tsx` - Login page stub
- [ ] Create `src/app/(dashboard)/layout.tsx` - Dashboard layout
- [ ] Create `src/middleware.ts` - Route protection

#### Task 7: Testing Setup (1-2 hours)
- [ ] Configure Jest for Next.js
- [ ] Create test for Button component
- [ ] Create test for API client

---

### Deliverables

After Phase 7.1 completion:

1. **Working project structure** with all folders populated
2. **Configured toolchain** (TypeScript, Tailwind, ESLint)
3. **Type-safe API client** ready for integration
4. **Reusable UI components** matching design system
5. **Layout shell** with responsive sidebar navigation
6. **Route protection** middleware ready for auth
7. **Landing page** and login page stubs

---

### Next Phases Preview

| Phase | Focus | Duration |
|-------|-------|----------|
| 7.2 | Authentication & Role-based Navigation | 2-3 days |
| 7.3 | Trainee Dashboard Implementation | 3-4 days |
| 7.4 | Mentor Dashboard Implementation | 3-4 days |
| 7.5 | Admin Dashboard Implementation | 3-4 days |
| 7.6 | AI Chat Interface | 2-3 days |
| 7.7 | Document Management Interface | 2-3 days |
| 7.8 | Integration Testing & Polish | 2-3 days |

---

## Summary

This planning document provides:

1. ✅ Current repository structure analysis
2. ✅ Recommended frontend folder organization
3. ✅ Complete API endpoint mapping (52 endpoints)
4. ✅ JWT authentication integration strategy
5. ✅ Role-based routing with middleware
6. ✅ Dashboard wireframes for all 3 roles + chat
7. ✅ Missing endpoint recommendations
8. ✅ Dependencies list with versions
9. ✅ Phase 7.1 implementation checklist

**Ready for your approval before implementation begins.**
