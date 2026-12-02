# AI Workforce Academy - Frontend

Next.js-based frontend for the AI Workforce Academy platform.

## 🛠️ Tech Stack

- **Framework:** Next.js 15
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Testing:** Jest + React Testing Library
- **State Management:** React Context / Custom Hooks
- **HTTP Client:** Fetch API (future: Axios or React Query)

## 📁 Structure

```
src/
├── app/                    # Next.js App Router
│   ├── (auth)/            # Authentication routes
│   ├── (dashboard)/       # Dashboard layout
│   ├── trainee/           # Trainee-specific pages
│   ├── mentor/            # Mentor-specific pages
│   ├── admin/             # Admin dashboard
│   ├── chat/              # AI chat interface
│   ├── courses/           # Course catalog
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Home page
├── components/            # Reusable components
│   ├── ui/               # UI primitives
│   ├── layout/           # Layout components
│   └── shared/           # Shared components
├── features/             # Feature-specific components
├── hooks/                # Custom React hooks
├── lib/                  # Utilities and helpers
├── services/             # API service clients
├── types/                # TypeScript types
└── styles/               # Global styles
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- npm or yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Access the app at `http://localhost:3000`

### Build for Production

```bash
npm run build
npm run start
```

### Type Checking

```bash
npm run type-check
```

### Linting

```bash
npm run lint
```

### Testing

```bash
npm test
npm run test:watch
```

## 📋 Features by Role

### Trainee
- View assigned courses
- Track progress
- Chat with AI mentor
- Take assessments
- View performance analytics

### Mentor
- View assigned trainees
- Create and assign courses
- Monitor trainee progress
- Provide feedback via AI-assisted interface

### Admin
- Manage users and roles
- Create courses and content
- Configure AI agents
- View system analytics

## 🔐 Security

- Secure authentication with Microsoft Entra ID
- Role-based access control at component level
- API requests include auth tokens
- CORS properly configured

## 📚 API Integration

All API calls are made through service clients in `src/services/`. Environment variables are configured in `.env.local`.

Base URL: `${NEXT_PUBLIC_API_URL}/api/v1`

Example service:

```typescript
// src/services/auth.ts
export const login = async (credentials) => {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    body: JSON.stringify(credentials),
  })
  return response.json()
}
```

## 🎨 Styling

Tailwind CSS is configured with custom theme in `tailwind.config.ts`. Global styles in `src/styles/globals.css`.

## 📦 Build Output

Production build output goes to `.next/` directory and is optimized for performance.

## 🐛 Debugging

- Use Next.js Developer Tools (browser extension)
- Enable React DevTools browser extension
- Check console for TypeScript errors
- Use `npm run type-check` before committing

## 📝 Conventions

- Component names: PascalCase
- Files: kebab-case (components) or camelCase (utils)
- Use absolute imports with `@/` aliases
- Keep components focused and single-responsibility

## 🚀 Deployment

Frontend is deployed via AWS App Runner or ECS. See main project deployment docs for details.
