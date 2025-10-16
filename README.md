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
   python -m venv venv
   ```

2. **Activate virtual environment:**
   - **macOS/Linux:** `source venv/bin/activate`
   - **Windows:** `venv\Scripts\activate`

3. **Install Python dependencies:**
   ```bash
   pip install fastapi uvicorn sqlalchemy alembic aiosqlite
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

## Development Workflow

1. Start backend server: `uvicorn main:app --reload --port 8000`
2. Start frontend server: `npm run dev` (runs on port 3000)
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