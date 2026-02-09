# Quick Start Guide: Todo Full-Stack Web Application

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or access to Neon Serverless PostgreSQL)
- Git

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Backend Setup

#### Navigate to Backend Directory
```bash
cd backend
```

#### Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Environment Variables
Create a `.env` file in the backend directory:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/todo_db
JWT_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=http://localhost:3000
```

#### Database Setup
```bash
# Run migrations
python -m alembic upgrade head
```

#### Start Backend Server
```bash
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

#### Navigate to Frontend Directory
```bash
cd frontend  # From project root
```

#### Install Dependencies
```bash
npm install
```

#### Environment Variables
Create a `.env.local` file in the frontend directory:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
```

#### Start Frontend Server
```bash
npm run dev
```

## Application Structure

### Backend (FastAPI)
- `app/main.py` - Main application entry point
- `app/models/` - Database models using SQLModel
- `app/schemas/` - Pydantic schemas for request/response validation
- `app/routes/` - API route handlers
- `app/middleware/auth.py` - JWT authentication middleware
- `app/database.py` - Database connection and session management

### Frontend (Next.js)
- `app/layout.tsx` - Root layout component
- `app/page.tsx` - Home page
- `app/auth/` - Authentication pages (sign-in, sign-up)
- `app/dashboard/` - Protected dashboard with todo functionality
- `components/` - Reusable UI components
- `lib/` - Helper functions and API clients

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user and get JWT token

### Tasks
- `GET /api/tasks` - Get all tasks for authenticated user
- `POST /api/tasks` - Create a new task
- `PUT /api/tasks/{task_id}` - Update a task
- `DELETE /api/tasks/{task_id}` - Delete a task
- `PATCH /api/tasks/{task_id}/toggle` - Toggle task completion status

## Running Tests

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Environment Configuration

### Development
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

### Production
- Update environment variables accordingly
- Use production-grade JWT secrets
- Configure proper CORS settings

## Troubleshooting

### Common Issues

1. **Database Connection Issues**:
   - Verify DATABASE_URL is correctly set
   - Ensure PostgreSQL server is running
   - Check that migrations have been applied

2. **Authentication Issues**:
   - Verify JWT_SECRET is properly set
   - Check that CORS settings allow frontend-backend communication

3. **Frontend-Backend Communication**:
   - Ensure NEXT_PUBLIC_API_URL points to the correct backend address
   - Verify that the backend is running when accessing frontend

### Useful Commands

- **Apply Database Migrations**: `alembic upgrade head`
- **Create New Migration**: `alembic revision --autogenerate -m "description"`
- **Format Python Code**: `black .`
- **Lint Python Code**: `flake8 .`
- **Format JavaScript/TypeScript**: `npm run format`
- **Lint JavaScript/TypeScript**: `npm run lint`

## Security Notes

- Never commit JWT secrets or database credentials to version control
- Use strong, random values for JWT_SECRET
- Implement proper input validation on both frontend and backend
- Use HTTPS in production environments
- Regularly update dependencies to address security vulnerabilities