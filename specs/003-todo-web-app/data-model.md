# Data Model: Todo Full-Stack Web Application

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

## State Transitions

### Task State Transitions
- `incomplete` → `completed`: When user marks task as complete
- `completed` → `incomplete`: When user unmarks task as complete

## Data Access Patterns

### User Queries
- Find user by email (for authentication)
- Create new user
- Update user information

### Task Queries
- Get all tasks for a specific user
- Get a specific task by ID (with user ownership verification)
- Create a new task for a user
- Update a task (with user ownership verification)
- Delete a task (with user ownership verification)

## Indexes for Performance
- User.email: Unique index for authentication lookup
- Task.user_id: Index for filtering tasks by user
- Task.created_at: Index for sorting tasks chronologically