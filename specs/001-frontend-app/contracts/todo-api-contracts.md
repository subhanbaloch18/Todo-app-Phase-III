# Todo API Contracts

## Authentication Endpoints

### POST /auth/register
**Description**: Register a new user account

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200)**:
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer",
  "user": {
    "id": "user_id",
    "email": "user@example.com"
  }
}
```

**Response (400)**:
```json
{
  "detail": "Error message"
}
```

### POST /auth/login
**Description**: Authenticate user and return JWT token

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200)**:
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer",
  "user": {
    "id": "user_id",
    "email": "user@example.com"
  }
}
```

**Response (401)**:
```json
{
  "detail": "Invalid credentials"
}
```

## Task Management Endpoints

### GET /tasks/
**Description**: Retrieve authenticated user's tasks

**Headers**:
```
Authorization: Bearer {jwt_token}
```

**Response (200)**:
```json
[
  {
    "id": "task_id",
    "title": "Sample Task",
    "description": "Task description",
    "completed": false,
    "user_id": "user_id",
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-01T00:00:00Z"
  }
]
```

**Response (401)**:
```json
{
  "detail": "Not authenticated"
}
```

### POST /tasks/
**Description**: Create a new task for authenticated user

**Headers**:
```
Authorization: Bearer {jwt_token}
```

**Request**:
```json
{
  "title": "New Task",
  "description": "Task description"
}
```

**Response (201)**:
```json
{
  "id": "task_id",
  "title": "New Task",
  "description": "Task description",
  "completed": false,
  "user_id": "user_id",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

**Response (400)**:
```json
{
  "detail": "Validation error"
}
```

**Response (401)**:
```json
{
  "detail": "Not authenticated"
}
```

### PATCH /tasks/{id}
**Description**: Update an existing task

**Headers**:
```
Authorization: Bearer {jwt_token}
```

**Request**:
```json
{
  "title": "Updated Task Title",
  "description": "Updated description",
  "completed": true
}
```

**Response (200)**:
```json
{
  "id": "task_id",
  "title": "Updated Task Title",
  "description": "Updated description",
  "completed": true,
  "user_id": "user_id",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-02T00:00:00Z"
}
```

**Response (401)**:
```json
{
  "detail": "Not authenticated"
}
```

**Response (404)**:
```json
{
  "detail": "Task not found"
}
```

### DELETE /tasks/{id}
**Description**: Delete a task

**Headers**:
```
Authorization: Bearer {jwt_token}
```

**Response (204)**:
No content

**Response (401)**:
```json
{
  "detail": "Not authenticated"
}
```

**Response (404)**:
```json
{
  "detail": "Task not found"
}
```

## Error Responses

### Common Error Format
```json
{
  "detail": "Human-readable error message"
}
```

### HTTP Status Codes
- 200: Success for GET, PATCH
- 201: Created for POST
- 204: No Content for DELETE
- 400: Bad Request (validation errors)
- 401: Unauthorized (not authenticated)
- 403: Forbidden (not authorized for resource)
- 404: Not Found (resource doesn't exist)
- 500: Internal Server Error