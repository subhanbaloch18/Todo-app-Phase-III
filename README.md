# Todo Full-Stack Web Application

A modern full-stack todo application with Next.js frontend and FastAPI backend.

## Architecture

- **Frontend**: Next.js 16+ (App Router) with Tailwind CSS
- **Backend**: FastAPI (Python) with SQLModel ORM
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth with JWT tokens

## Local Development

### Prerequisites

- Node.js 18+
- Python 3.9+
- PostgreSQL database (or Neon Serverless)

### Setup Backend

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file with your configuration:
```env
DATABASE_URL=your_postgres_connection_string
JWT_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random-at-least-32-characters-for-security
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,https://*.vercel.app
```

5. Start the backend:
```bash
uvicorn app.main:app --reload
```

### Setup Frontend

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_SECRET=your-super-secret-key-change-this-in-production
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
JWT_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random-at-least-32-characters-for-security
DATABASE_URL=your_postgres_connection_string
NEXT_PUBLIC_MIN_PASSWORD_LENGTH=12
```

4. Start the frontend:
```bash
npm run dev
```

## Deployment

### Backend Deployment

Deploy the FastAPI backend to a service like Render, Railway, or AWS:

1. Create a deployment with the backend folder
2. Set environment variables in your deployment platform
3. Use the provided `Procfile` for deployment configuration

### Frontend Deployment

Deploy the Next.js frontend to Vercel:

1. Connect your repository to Vercel
2. Set the build command to `npm run build`
3. Set environment variables in Vercel dashboard
4. Update the `NEXT_PUBLIC_API_URL` to point to your deployed backend

## Features

- User authentication with email/password (Better Auth)
- Secure JWT-based authorization
- Full CRUD operations for tasks
- Responsive UI with Tailwind CSS
- Server-side rendering and SEO optimization
- Rate limiting and security measures

## API Endpoints

### Authentication
- `POST /api/auth/sign-up` - User registration
- `POST /api/auth/sign-in` - User login
- `POST /api/auth/sign-out` - User logout
- `GET /api/auth/me` - Get current user profile

### Tasks
- `GET /api/tasks` - Get all tasks for current user
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/{task_id}` - Get a specific task
- `PUT /api/tasks/{task_id}` - Update a task
- `PATCH /api/tasks/{task_id}/toggle` - Toggle task completion
- `DELETE /api/tasks/{task_id}` - Delete a task

## Security

- JWT token-based authentication
- Password hashing with Argon2
- Rate limiting on auth endpoints
- Input validation and sanitization
- Secure session management
- CORS configuration

## Project Structure

```
├── frontend/                 # Next.js frontend
│   ├── app/                 # App Router pages
│   ├── components/          # Reusable components
│   ├── lib/                 # Utilities and API clients
│   └── public/              # Static assets
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py          # Application entry point
│   │   ├── routes/          # API routes
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── middleware/      # Authentication middleware
│   │   └── services/        # Business logic
│   └── requirements.txt     # Python dependencies
└── docs/                    # Documentation
```