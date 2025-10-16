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
  pytest tests/         # Run tests
  ```

#### **IMPORTANT: Ruff Linting Requirements**
All code must pass Ruff linter with zero errors or warnings. The project uses pre-commit hooks that run automatically on commit.

**Key Linting Rules:**
- Use `[*list, item]` instead of `list + [item]` for list concatenation (RUF005)
- Prefix unused function arguments with underscore (ARG001) - e.g., `_logger`, `_method_name`
- Combine nested if statements using `and` operator (SIM102)
- Use double quotes for strings (flake8-quotes)
- Follow proper import ordering (isort)
- Use proper indentation (4 spaces)
- Remove trailing whitespace

**Manual Linting Commands:**
```bash
# Check for linting issues
ruff check .

# Auto-fix linting issues
ruff check --fix .

# Format code
ruff format .

# Check import order
ruff check --select I .

# Fix import order
ruff check --select I --fix .
```

**Pre-commit Hooks:**
All commits automatically run Ruff linting, formatting, and various quality checks. **Never commit code that fails Ruff checks.**

### Frontend Tools
- **ESLint & Prettier**: Linting and formatting for TypeScript/React
  ```bash
  cd frontend
  npm run lint          # Check for linting issues
  npm run format        # Format code
  npm test             # Run tests (when test script is configured)
  ```

### Test Structure
- **Backend tests**: Located in `backend/tests/` with shared fixtures in `conftest.py`
- **Frontend tests**: Located in `frontend/__tests__/` following Next.js conventions
- **Test commands**: Use `pytest tests/` for backend, `npm test` for frontend

## Development Workflow

1. Start backend server: `cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000`
2. Start frontend server: `cd frontend && npm run dev` (runs on port 3000)
3. Visit `http://localhost:3000` to view the application

## Project Structure

```
hello-world-app/
├── backend/                # FastAPI application
│   ├── app/               # FastAPI source code
│   │   ├── __init__.py
│   │   └── main.py        # FastAPI application
│   ├── tests/             # All backend tests
│   │   ├── __init__.py
│   │   ├── conftest.py    # pytest fixtures
│   │   └── test_api.py    # API tests
│   ├── .env               # Environment variables
│   └── .venv/             # Python virtual environment
├── frontend/              # Next.js application
│   ├── src/               # Next.js source code
│   ├── __tests__/         # All frontend tests
│   │   ├── page.test.tsx  # Page component tests
│   │   └── utils.test.ts  # Utility function tests
│   └── node_modules/      # Node.js dependencies
├── overall-plan.md        # Development plan
└── README.md              # This file
```

## Getting Started

1. Clone this repository
2. Follow the environment setup instructions above
