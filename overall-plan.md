# Hello World Web App Development Plan

## Overview
Build a full-stack web application using Next.js (frontend) and FastAPI (backend) with SQLite database.

## Architecture Decision
- **Async/Sync Choice**: Use **async** FastAPI with async SQLAlchemy for better performance and future scalability
- **Database**: SQLite with async aiosqlite driver
- **Migration Strategy**: Prove connectivity first, then establish Alembic baseline for future Postgres migration

## Development Steps

### 1. Repo & Tooling Setup
- Follow setup process in README
- Initialize Git repository (if not already done)
- Set up Python virtual environment and install dependencies
- Create comprehensive `.gitignore` (include `.env`, `__pycache__`, `node_modules/`, etc.)
- Set up lint/format/test tools:
  - **Backend**: Ruff (linting/formatting), pytest (testing)
  - **Frontend**: ESLint, Prettier
- Add one tiny backend test (hits `/api/hello`) and run it to verify tooling works

### 2. Backend Skeleton
- Initialize FastAPI application with async support
- Create a single GET route `/api/hello`
- Enable CORS for `http://localhost:3000`
- **Decide sync vs async now** (async recommended for future Postgres scalability)
- Test basic API functionality

### 3. Configuration Management
- Add `.env` file for configuration:
  - `DATABASE_URL` (SQLite file path)
  - `CORS_ORIGINS` (allowed frontend URLs)
  - `PORT` (API server port)
- Update FastAPI app to read config from environment variables from day one
- Document required environment variables

### 4. Database Milestone (Grouped & Ordered)

#### 4a. Connectivity & Model
- Choose SQLite URL and configure async SQLAlchemy connection
- Set PRAGMAs: foreign keys ON, WAL mode, busy timeout
- Define minimal async model (e.g., `Visit` with id, timestamp, count)
- Set up async session management

#### 4b. First Schema
- Create tables using `Base.metadata.create_all()` to verify the plumbing
- Test database connectivity and basic model operations
- Confirm async database operations work correctly

#### 4c. Migrations On
- Initialize Alembic in `backend/` directory
- Generate baseline migration (either "stamp" current schema or recreate via migration)
- Ensure `alembic upgrade head` runs cleanly
- **Rationale**: Prove connectivity first, then lock in migration history for future Postgres migration

### 5. Frontend Implementation
- Build Next.js page that fetches from `/api/hello`
- Display API message with proper error handling
- Add loading states and error boundaries
- Test frontend-backend communication

### 6. Integration & Testing
- Add one database-backed endpoint (e.g., visit counter at `/api/visits`)
- Update UI to display live data from database
- Test complete data flow: frontend → API → database → response
- Verify data persistence across page refreshes
- **Tests**: API unit test + one integration test that exercises the database path
- Add basic frontend component tests

### 7. Documentation
- Create minimal documentation:
  - Root README with setup instructions
  - Backend README with API documentation
  - Frontend README with development commands
- Document migration workflow and database setup