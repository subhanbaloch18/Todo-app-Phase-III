# Quick Start Guide: Todo Frontend Application

## Prerequisites

- Node.js 18+ installed
- npm or yarn package manager
- Access to the Todo backend API (assumes running on http://localhost:8000)

## Setup Instructions

### 1. Clone and Navigate to Frontend Directory
```bash
cd frontend
```

### 2. Install Dependencies
```bash
npm install
# or
yarn install
```

### 3. Environment Configuration
Create a `.env.local` file in the frontend directory with the following:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
```

### 4. Run the Development Server
```bash
npm run dev
# or
yarn dev
```

The application will be available at `http://localhost:3000`

## Key Features

### Authentication Flow
- Navigate to `/auth/sign-up` to create an account
- Navigate to `/auth/sign-in` to log in
- Protected routes redirect unauthenticated users to sign-in

### Task Management
- Visit `/dashboard` to manage your tasks after logging in
- Create new tasks using the form
- Toggle task completion status
- Delete tasks as needed

### API Integration
- All API calls automatically include JWT tokens
- Error handling for failed requests
- Loading states during API operations

## Project Structure

```
frontend/
├── app/                 # Next.js App Router pages
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Home/Landing page
│   ├── auth/            # Authentication pages
│   │   ├── sign-in/page.tsx
│   │   └── sign-up/page.tsx
│   └── dashboard/       # Protected dashboard pages
│       └── page.tsx
├── components/          # Reusable React components
│   ├── TaskList.tsx     # Task list component
│   ├── TaskItem.tsx     # Individual task component
│   └── AuthForm.tsx     # Authentication form component
├── lib/                 # Utilities and helpers
│   ├── auth.ts          # Better Auth configuration
│   └── api.ts           # API client functions
├── public/              # Static assets
├── package.json         # Node.js dependencies
└── tsconfig.json        # TypeScript configuration
```

## API Endpoints Used

The frontend communicates with the backend API:

- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /tasks/` - Retrieve user's tasks
- `POST /tasks/` - Create a new task
- `PATCH /tasks/{id}` - Update a task
- `DELETE /tasks/{id}` - Delete a task

## Troubleshooting

### Common Issues

1. **API Connection Errors**: Ensure the backend is running on the configured URL
2. **Authentication Issues**: Check that JWT tokens are being properly sent with requests
3. **Route Protection**: Verify that unauthenticated users are redirected to sign-in

### Environment Variables
- `NEXT_PUBLIC_API_URL`: URL of the backend API
- `NEXT_PUBLIC_BETTER_AUTH_URL`: URL for Better Auth (usually same as frontend)

## Development Commands

```bash
# Run development server
npm run dev

# Build for production
npm run build

# Run production build locally
npm start

# Run linting
npm run lint
```