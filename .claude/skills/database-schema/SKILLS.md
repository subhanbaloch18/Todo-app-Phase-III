---
name: database-schema-design
description: Design relational database schemas, create tables, and manage migrations. Use when user needs database structure, schema planning, or migrations.
---

# Database Schema Design

## Instructions
Create and manage database structures with these features:

1. **Schema Design Best Practices**
   - Normalize tables (avoid redundancy)
   - Use proper data types
   - Define primary keys and foreign keys
   - Apply indexing for performance

2. **Table Creation**
   - Clear table naming conventions
   - Required and optional fields
   - Constraints (NOT NULL, UNIQUE, DEFAULT)
   - Relationships (one-to-one, one-to-many, many-to-many)

3. **Migrations Management**
   - Version-controlled migrations
   - Forward and rollback support
   - Incremental schema changes
   - Safe production-ready migrations

4. **Scalability & Maintainability**
   - Extensible schema design
   - Separation of concerns
   - Audit fields (created_at, updated_at)
   - Soft deletes where applicable

## Example Code

### SQL Table Example
```sql
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
