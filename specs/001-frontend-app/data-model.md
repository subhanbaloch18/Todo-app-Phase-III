# Data Model: Todo Frontend Application

## Entity: User

**Fields**:
- id: String (unique identifier from backend)
- email: String (user's email address)
- isLoggedIn: Boolean (authentication status)

**Relationships**:
- Has many Tasks (via backend API)

**State Transitions**:
- Unauthenticated → Authenticating (during login/signup)
- Authenticating → Authenticated (on successful login/signup)
- Authenticated → Unauthenticated (on logout)

## Entity: Task

**Fields**:
- id: String (unique identifier from backend)
- title: String (task title)
- description: String (optional task description)
- completed: Boolean (completion status)
- userId: String (foreign key to User from backend)
- createdAt: DateTime (creation timestamp from backend)
- updatedAt: DateTime (last update timestamp from backend)

**Relationships**:
- Belongs to User (via backend API)

**State Transitions**:
- Pending → Completed (when task is marked as done)
- Completed → Pending (when task is marked as undone)

## Entity: Session

**Fields**:
- token: String (JWT token from backend)
- expiresAt: DateTime (expiration time)
- user: User object (associated user data)

**State Transitions**:
- Active → Expired (when token expires)
- Expired → Active (after token refresh or re-authentication)

## Entity: APIResponse

**Fields**:
- data: Object (response payload)
- error: Object (error details if applicable)
- status: Number (HTTP status code)

**Validation Rules**:
- data must be present when no error occurs
- error must be present when status indicates failure
- status must be valid HTTP status code

## State Management

**Application State**:
- Authentication state (logged in/out)
- Loading states (during API calls)
- Error states (for error handling)
- Task list state (for UI updates)
- Form states (for user inputs)

**Persistence**:
- Session data stored in browser (cookies/local storage)
- Task data persisted via backend API
- No local persistence beyond session management