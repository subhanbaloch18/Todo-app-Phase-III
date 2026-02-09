# Data Model: Authentication & Security

## Entity Definitions

### User Entity
- **Fields**:
  - id: UUID (Primary Key, Auto-generated)
  - email: String (Unique, Indexed, Required, Validated as email format)
  - password_hash: String (Required, Securely hashed with bcrypt/argon2)
  - created_at: DateTime (Auto-generated on creation)
  - updated_at: DateTime (Auto-generated on update)
- **Relationships**:
  - Has many Tasks (one-to-many relationship)
- **Validation Rules**:
  - Email must be valid email format
  - Email must be unique across all users
  - Password must meet security requirements (min length, complexity)

### Task Entity
- **Fields**:
  - id: UUID (Primary Key, Auto-generated)
  - title: String (Required, Max length 255)
  - description: Text (Optional, Unlimited length)
  - completed: Boolean (Default: False)
  - user_id: UUID (Foreign Key, References User.id, Required)
  - created_at: DateTime (Auto-generated on creation)
  - updated_at: DateTime (Auto-generated on update)
- **Relationships**:
  - Belongs to one User (many-to-one relationship)
- **Validation Rules**:
  - Title must not be empty
  - User must exist before task can be created
  - Only the owner can modify/delete the task

## Database Schema Relationships

```
User (1) <---> (Many) Task
```

- A User can have multiple Tasks
- Each Task belongs to exactly one User
- When a User is deleted, their Tasks should be deleted (CASCADE delete)
- Foreign key constraint ensures referential integrity

## JWT Token Structure

### Payload Claims
- **sub**: User ID (UUID) - Subject identifier
- **email**: User email address
- **iat**: Issued At timestamp (Unix timestamp)
- **exp**: Expiration timestamp (Unix timestamp)
- **jti**: JWT ID for potential revocation (optional)

### Token Verification Requirements
- Signature must be valid using shared secret
- Current time must be before expiration (exp claim)
- Token must not be in revocation blacklist (if implemented)

## Authentication Session Flow

### Registration Process
1. User submits registration form with email and password
2. Password is validated against security requirements
3. Password is hashed securely using bcrypt
4. User record is created in database
5. JWT token is generated and returned to client

### Login Process
1. User submits email and password
2. Credentials are validated against stored values
3. JWT token is generated with user claims
4. Token is returned to client for subsequent requests

### Token Usage Flow
1. Client stores JWT token securely
2. For each protected API request, client adds Authorization: Bearer {token}
3. Server extracts and validates JWT
4. User identity is derived from token claims
5. Request is processed with user context

## State Transitions

### Task State Transitions
- `incomplete` → `completed`: When user marks task as complete
- `completed` → `incomplete`: When user unmarks task as complete

### Token State
- `valid` → `expired`: When token lifetime exceeds configured duration
- `active` → `revoked`: When user explicitly logs out or token is invalidated

## Data Access Patterns

### User Queries
- Find user by email (for authentication)
- Create new user
- Update user information

### Task Queries
- Get all tasks for a specific user (with user ownership verification)
- Get a specific task by ID (with user ownership verification)
- Create a new task for a user
- Update a task (with user ownership verification)
- Delete a task (with user ownership verification)

## Security Enforcement Points

### At Database Level
- All queries filtering tasks by user ID
- Foreign key constraints ensuring referential integrity
- User ID column indexed for efficient filtering

### At Application Level
- User ID derived from JWT token, never from request body
- Ownership verification for each task access
- 403 Forbidden responses for cross-user access attempts

## Indexes for Performance
- User.email: Unique index for authentication lookup
- Task.user_id: Index for filtering tasks by user
- Task.created_at: Index for sorting tasks chronologically