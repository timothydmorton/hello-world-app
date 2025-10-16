# Hello World Web App

A full-stack web application built with Next.js (frontend) and FastAPI (backend) with SQLite database.

## Prerequisites

Before starting development, ensure you have the following installed on your system:

### Required Software

1. **Node.js** (v18 or later)
   - Download from [nodejs.org](https://nodejs.org/)
   - Verify installation: `node --version` and `npm --version`

2. **Python** (v3.8 or later)
   - Download from [python.org](https://python.org/)
   - Verify installation: `python --version` or `python3 --version`

3. **Git**
   - Download from [git-scm.com](https://git-scm.com/)
   - Verify installation: `git --version`

### Development Tools (Recommended)

1. **VS Code** or your preferred code editor
2. **Python extension** for VS Code (if using VS Code)
3. **ESLint extension** for VS Code (if using VS Code)

## Environment Setup

### Backend Environment

1. **Create Python virtual environment:**
   ```bash
   cd backend
   python -m venv .venv
   ```

2. **Activate virtual environment:**
   - **macOS/Linux:** `source .venv/bin/activate`
   - **Windows:** `.venv\Scripts\activate`

3. **Install Python dependencies:**
   ```bash
   pip install fastapi uvicorn sqlalchemy alembic aiosqlite python-dotenv
   ```

4. **Install development tools:**
   ```bash
   pip install ruff pytest pytest-asyncio httpx
   ```

### Frontend Environment

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

3. **Install development tools:**
   ```bash
   npm install --save-dev eslint prettier @types/jest jest
   ```

## Environment Variables

Create a `.env` file in the `backend/` directory with the following variables:

```bash
# Database
DATABASE_URL=sqlite+aiosqlite:///./app.db

# Server Configuration
PORT=8000

# CORS Configuration
CORS_ORIGINS=http://localhost:3000
```

**Note**: The `.env` file is already included in `.gitignore` and should not be committed to version control.

## Development Tools

### Backend Tools
- **Ruff**: Linting and formatting for Python
  ```bash
  cd backend && source .venv/bin/activate
  ruff check .          # Check for linting issues
  ruff format .         # Format code
  pytest               # Run tests
  ```

### Frontend Tools
- **ESLint & Prettier**: Linting and formatting for TypeScript/React
  ```bash
  cd frontend
  npm run lint          # Check for linting issues
  npm run format        # Format code
  npm test             # Run tests
  ```

## Development Workflow

1. Start backend server: `cd backend && source .venv/bin/activate && uvicorn main:app --reload --port 8000`
2. Start frontend server: `cd frontend && npm run dev` (runs on port 3000)
3. Visit `http://localhost:3000` to view the application

## Project Structure

```
hello-world-app/
├── backend/          # FastAPI application
├── frontend/         # Next.js application
├── overall-plan.md   # Development plan
└── README.md         # This file
```

## Getting Started

1. Clone this repository
2. Follow the environment setup instructions above
3. Execute the development plan in [overall-plan.md](./overall-plan.md)
4. Start building your web app!

## Development Plan

This project follows a structured development plan outlined in [overall-plan.md](./overall-plan.md). The plan includes:

- **Step 1**: Repo & Tooling Setup (linting, formatting, testing)
- **Step 2**: FastAPI Backend Skeleton
- **Step 3**: Configuration Management (.env setup)
- **Step 4**: Database Milestone (SQLite + Alembic)
- **Step 5**: Frontend Implementation
- **Step 6**: Integration & Testing
- **Step 7**: Documentation

Follow the plan step-by-step for the best development experience.