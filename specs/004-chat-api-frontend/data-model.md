# Data Model: Chat API & Frontend Integration Layer

**Feature**: 004-chat-api-frontend
**Date**: 2026-02-09

## Existing Entities (unchanged)

### User
- `id`: UUID (PK)
- `email`: string (unique, not null, max 255)
- `password_hash`: string (not null)
- `created_at`: datetime
- `updated_at`: datetime
- Relationships: `tasks` (one-to-many), `conversations` (one-to-many)

### Task
- `id`: UUID (PK)
- `title`: string (not null, max 255)
- `description`: string (optional)
- `completed`: boolean (default false)
- `user_id`: UUID (FK → users.id, CASCADE)
- `created_at`: datetime
- `updated_at`: datetime

## New Entities

### Conversation
Represents a chat session between a user and the AI assistant.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `id` | UUID | PK, default uuid4 | |
| `user_id` | UUID | FK → users.id, CASCADE, NOT NULL | Owner of conversation |
| `created_at` | datetime | NOT NULL, default utcnow | |
| `updated_at` | datetime | NOT NULL, default utcnow | Updated on each new message |

**Indexes**:
- `ix_conversations_user_id` on `user_id` (filter by user)
- `ix_conversations_updated_at` on `updated_at` (order by recent)

**Relationships**:
- `user`: many-to-one → User
- `messages`: one-to-many → Message (ordered by created_at)

### Message
Represents a single message within a conversation.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `id` | UUID | PK, default uuid4 | |
| `conversation_id` | UUID | FK → conversations.id, CASCADE, NOT NULL | Parent conversation |
| `user_id` | UUID | FK → users.id, CASCADE, NOT NULL | Owner (redundant for query perf) |
| `role` | string | NOT NULL, max 20 | "user" or "assistant" |
| `content` | text | NOT NULL, max 4000 for user role | Message content |
| `created_at` | datetime | NOT NULL, default utcnow | |

**Indexes**:
- `ix_messages_conversation_id` on `conversation_id` (fetch history)
- `ix_messages_user_id` on `user_id` (user isolation queries)
- `ix_messages_created_at` on `created_at` (chronological ordering)

**Relationships**:
- `conversation`: many-to-one → Conversation
- `user`: many-to-one → User

**Validation rules**:
- `role` MUST be one of: "user", "assistant"
- `content` MUST NOT be empty string
- `content` for role="user" MUST be <= 4000 characters
- `user_id` on Message MUST match `user_id` on parent Conversation

## Entity Relationship Diagram

```text
┌──────────┐       ┌───────────────┐       ┌──────────┐
│  User    │1    * │ Conversation  │1    * │ Message  │
│──────────│───────│───────────────│───────│──────────│
│ id (PK)  │       │ id (PK)       │       │ id (PK)  │
│ email    │       │ user_id (FK)  │       │ conv_id  │
│ pass_hash│       │ created_at    │       │ user_id  │
│ created  │       │ updated_at    │       │ role     │
│ updated  │       └───────────────┘       │ content  │
└──────────┘                               │ created  │
      │                                    └──────────┘
      │1    *
┌──────────┐
│  Task    │
│──────────│
│ id (PK)  │
│ title    │
│ desc     │
│ completed│
│ user_id  │
│ created  │
│ updated  │
└──────────┘
```

## State Transitions

### Conversation lifecycle
1. **Created**: First message in a new conversation → Conversation
   record created, first Message stored
2. **Active**: Subsequent messages → new Message records appended,
   `updated_at` refreshed
3. No explicit "closed" state; conversations remain indefinitely

### Message lifecycle
1. **Created**: Immutable once stored. Messages are never updated
   or deleted (audit trail).
