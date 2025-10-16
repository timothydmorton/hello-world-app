# AI Agent Development Guidelines

## Overview

This document provides comprehensive guidelines for AI agents and developers working on the Hello World App backend. It covers coding standards, best practices, project structure, and specific requirements for maintaining code quality and consistency.

## Project Architecture

### Technology Stack
- **Framework**: FastAPI (async-first)
- **Database**: SQLAlchemy 2.0+ with async support
- **Settings**: Pydantic Settings with validation
- **Logging**: Structured logging with structlog
- **Testing**: pytest with async support
- **Code Quality**: Ruff (linting + formatting)
- **Version Control**: Git with pre-commit hooks

### Project Structure
```
backend/
├── app/
│   ├── __init__.py          # Version constant
│   ├── main.py              # FastAPI app factory
│   ├── settings.py          # Pydantic Settings
│   └── logging/             # Structured logging
│       ├── __init__.py
│       └── config.py
├── tests/
│   ├── conftest.py          # Shared fixtures
│   ├── test_*.py           # Test modules
├── .env.example            # Environment variables template
├── pyproject.toml          # Project configuration
└── AGENTS.md              # This file
```

## Coding Standards

### 1. Ruff Linting Requirements (CRITICAL)

**ALL code must pass Ruff linter with zero errors or warnings.**

#### Key Rules:
- **List concatenation (RUF005)**: Use `[*list, item]` instead of `list + [item]`
- **Unused arguments (ARG001)**: Prefix with underscore (`_arg_name`)
- **Nested if statements (SIM102)**: Combine with `and` operator
- **String quotes (Q)**: Use double quotes only
- **Import ordering (I)**: Standard → Third-party → Local
- **Indentation**: 4 spaces, no tabs
- **Line length**: 88 characters maximum

#### Commands:
```bash
ruff check .          # Check for issues
ruff check --fix .    # Auto-fix issues
ruff format .         # Format code
```

### 2. Type Hints (MANDATORY)

**All functions must have complete type hints.**

```python
# ✅ Good
def create_user(name: str, email: str, age: int | None = None) -> User:
    """Create a new user with validation."""
    return User(name=name, email=email, age=age)

# ❌ Bad
def create_user(name, email, age=None):
    return User(name=name, email=email, age=age)
```

### 3. Async/Await Patterns

**Use async/await consistently for I/O operations.**

```python
# ✅ Good
async def get_user_by_id(user_id: int) -> User | None:
    """Get user by ID from database."""
    async with get_db_session() as session:
        result = await session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

# ❌ Bad
def get_user_by_id(user_id: int) -> User | None:
    # Synchronous database call
    pass
```

### 4. Error Handling

**Use structured error handling with proper logging.**

```python
# ✅ Good
async def process_payment(amount: float) -> PaymentResult:
    """Process payment with error handling."""
    logger = get_logger(__name__)

    try:
        result = await payment_service.charge(amount)
        logger.info("Payment processed successfully", amount=amount, payment_id=result.id)
        return result
    except PaymentError as e:
        logger.error("Payment failed", amount=amount, error=str(e))
        raise HTTPException(status_code=400, detail="Payment processing failed")
    except Exception as e:
        logger.error("Unexpected payment error", amount=amount, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
```

### 5. Settings and Configuration

**Use Pydantic Settings for all configuration.**

```python
# ✅ Good - in settings.py
class Settings(BaseSettings):
    """Application settings with validation."""

    database_url: AnyUrl | str = Field(
        default="sqlite+aiosqlite:///./app.db",
        description="Database connection URL"
    )

    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )

    @computed_field
    @property
    def effective_log_format(self) -> str:
        """Determine log format based on DEBUG setting."""
        return "pretty" if self.debug else "json"
```

## Testing Standards

### 1. Test Structure

**Follow pytest conventions with proper fixtures.**

```python
# ✅ Good - in tests/test_users.py
import pytest
from httpx import AsyncClient
from app.main import create_app
from app.settings import Settings

@pytest.fixture
async def test_client() -> AsyncClient:
    """Create test client with test settings."""
    settings = Settings(database_url="sqlite+aiosqlite:///:memory:")
    app = create_app(settings)
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.mark.asyncio
async def test_create_user_success(test_client: AsyncClient) -> None:
    """Test successful user creation."""
    response = await test_client.post(
        "/api/users",
        json={"name": "John Doe", "email": "john@example.com"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
```

### 2. Test Naming

**Use descriptive test names that explain the scenario.**

```python
# ✅ Good
def test_user_creation_with_valid_data_returns_201()
def test_user_creation_with_duplicate_email_returns_409()
def test_user_creation_with_invalid_email_returns_422()

# ❌ Bad
def test_create_user()
def test_user_error()
def test_validation()
```

### 3. Test Isolation

**Each test must be independent and not affect others.**

```python
# ✅ Good
@pytest.fixture
async def clean_database() -> None:
    """Ensure clean database for each test."""
    # Setup
    yield
    # Cleanup
    await clear_all_tables()
```

## Logging Standards

### 1. Structured Logging

**Use structlog for all logging with proper context.**

```python
# ✅ Good
from app.logging import get_logger

logger = get_logger(__name__)

async def create_user(user_data: UserCreate) -> User:
    """Create user with structured logging."""
    logger.info(
        "Creating new user",
        email=user_data.email,
        name=user_data.name
    )

    try:
        user = await user_service.create(user_data)
        logger.info(
            "User created successfully",
            user_id=user.id,
            email=user.email
        )
        return user
    except ValidationError as e:
        logger.error(
            "User creation failed - validation error",
            email=user_data.email,
            error=str(e)
        )
        raise
```

### 2. Log Levels

**Use appropriate log levels consistently.**

- **DEBUG**: Detailed information for debugging
- **INFO**: General information about application flow
- **WARNING**: Something unexpected happened but application continues
- **ERROR**: Error occurred but application can continue
- **CRITICAL**: Serious error that may cause application to stop

### 3. Sensitive Data

**Never log sensitive information.**

```python
# ✅ Good
logger.info("User login attempt", user_id=user.id, ip_address=request.client.host)

# ❌ Bad
logger.info("User login", password=user.password, token=user.access_token)
```

## Database Standards

### 1. SQLAlchemy 2.0+ Style

**Use modern SQLAlchemy patterns.**

```python
# ✅ Good
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    """Get user by email using modern SQLAlchemy."""
    result = await session.execute(
        select(User).where(User.email == email)
    )
    return result.scalar_one_or_none()

# ❌ Bad
def get_user_by_email(session, email):
    return session.query(User).filter(User.email == email).first()
```

### 2. Database Sessions

**Use async context managers for database sessions.**

```python
# ✅ Good
async def create_user(user_data: UserCreate) -> User:
    """Create user with proper session management."""
    async with get_db_session() as session:
        user = User(**user_data.model_dump())
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user
```

## API Standards

### 1. FastAPI Route Structure

**Follow consistent route patterns.**

```python
# ✅ Good
@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user)
) -> User:
    """Create a new user."""
    return await user_service.create(user_data)

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user)
) -> User:
    """Get user by ID."""
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

### 2. Response Models

**Use Pydantic models for all API responses.**

```python
# ✅ Good
class UserResponse(BaseModel):
    """User response model."""
    id: int
    name: str
    email: str
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
```

### 3. Error Responses

**Use consistent error response format.**

```python
# ✅ Good
class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str
    error_code: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

## Security Standards

### 1. Input Validation

**Validate all inputs using Pydantic models.**

```python
# ✅ Good
class UserCreate(BaseModel):
    """User creation model with validation."""
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(description="Valid email address")
    age: int | None = Field(None, ge=0, le=150, description="Age in years")
```

### 2. Authentication

**Use proper authentication patterns.**

```python
# ✅ Good
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_db_session)
) -> User:
    """Get current authenticated user."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await get_user_by_id(session, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user
```

## Performance Standards

### 1. Database Queries

**Optimize database queries and avoid N+1 problems.**

```python
# ✅ Good - Use eager loading
async def get_users_with_posts() -> list[User]:
    """Get users with their posts efficiently."""
    async with get_db_session() as session:
        result = await session.execute(
            select(User).options(selectinload(User.posts))
        )
        return list(result.scalars().all())

# ❌ Bad - N+1 query problem
async def get_users_with_posts_bad() -> list[User]:
    users = await get_all_users()
    for user in users:
        user.posts = await get_posts_by_user_id(user.id)  # N+1 queries
    return users
```

### 2. Caching

**Use caching for expensive operations.**

```python
# ✅ Good
from functools import lru_cache

@lru_cache(maxsize=128)
def get_settings() -> Settings:
    """Get cached settings."""
    return Settings()
```

## Documentation Standards

### 1. Docstrings

**Use Google-style docstrings for all functions.**

```python
# ✅ Good
async def create_user(user_data: UserCreate) -> User:
    """Create a new user in the system.

    Args:
        user_data: User creation data with validation

    Returns:
        Created user instance

    Raises:
        ValidationError: If user data is invalid
        IntegrityError: If user with email already exists

    Example:
        >>> user_data = UserCreate(name="John", email="john@example.com")
        >>> user = await create_user(user_data)
        >>> print(user.name)
        John
    """
    # Implementation here
```

### 2. Type Annotations

**Use complete type annotations with generics.**

```python
# ✅ Good
from typing import TypeVar, Generic

T = TypeVar('T')

class Repository(Generic[T]):
    """Generic repository for database operations."""

    async def find_by_id(self, id: int) -> T | None:
        """Find entity by ID."""
        pass

    async def find_all(self, limit: int = 100, offset: int = 0) -> list[T]:
        """Find all entities with pagination."""
        pass
```

## Git and Version Control

### 1. Commit Messages

**Use conventional commit format.**

```
feat: add user authentication system
fix: resolve database connection timeout
docs: update API documentation
test: add unit tests for user service
refactor: simplify logging configuration
```

### 2. Branch Naming

**Use descriptive branch names.**

```
feature/user-authentication
bugfix/database-timeout
hotfix/security-patch
refactor/logging-system
```

### 3. Pre-commit Hooks

**All commits must pass pre-commit hooks.**

The project uses pre-commit hooks that run:
- Ruff linting and formatting
- Trailing whitespace removal
- File formatting
- Security checks
- Various quality checks

## Development Workflow

### 1. Before Starting Work

1. **Activate virtual environment**: `source .venv/bin/activate`
2. **Install dependencies**: `pip install -e ".[dev]"`
3. **Run tests**: `pytest tests/ -v`
4. **Check linting**: `ruff check .`

### 2. During Development

1. **Write tests first** (TDD approach)
2. **Run tests frequently**: `pytest tests/ -v`
3. **Check linting**: `ruff check .`
4. **Format code**: `ruff format .`
5. **Stage changes for user review** - AI agents should prepare changes but not commit

### 3. Before Committing

1. **Run all tests**: `pytest tests/ -v`
2. **Check linting**: `ruff check .`
3. **Format code**: `ruff format .`
4. **Review changes**: `git diff`
5. **Let the user commit** - AI agents should not commit changes unless explicitly requested

## Common Patterns

### 1. Service Layer Pattern

```python
# ✅ Good - Service layer
class UserService:
    """User business logic service."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_user(self, user_data: UserCreate) -> User:
        """Create user with business logic."""
        # Validation
        if await self.email_exists(user_data.email):
            raise ValueError("Email already exists")

        # Create user
        user = User(**user_data.model_dump())
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none() is not None
```

### 2. Dependency Injection

```python
# ✅ Good - Dependency injection
async def get_user_service(session: AsyncSession = Depends(get_db_session)) -> UserService:
    """Get user service with database session."""
    return UserService(session)

@router.post("/users")
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
) -> User:
    """Create user endpoint."""
    return await user_service.create_user(user_data)
```

## Troubleshooting

### 1. Common Issues

**Ruff linting errors:**
```bash
ruff check --fix .  # Auto-fix issues
```

**Import errors:**
```bash
ruff check --select I --fix .  # Fix import order
```

**Test failures:**
```bash
pytest tests/ -v --tb=short  # Run with short traceback
```

**Database connection issues:**
- Check `.env` file configuration
- Verify database URL format
- Ensure database is running

### 2. Getting Help

1. **Check existing tests** for examples
2. **Review similar code** in the codebase
3. **Read documentation** for libraries used
4. **Run linting** to identify issues
5. **Check pre-commit hook output** for guidance

## AI Agent Workflow Guidelines

### Code Quality Workflow
1. **Run pre-commit checks** during development to ensure code quality
2. **Fix linting issues** automatically when possible
3. **Stage changes** for user review but do not commit
4. **Let the user control** when and how to commit changes
5. **Only commit** when explicitly requested by the user

### Pre-commit Check Commands
```bash
# Run these during development to ensure quality
ruff check .          # Check for linting issues
ruff check --fix .    # Auto-fix issues when possible
ruff format .         # Format code
pytest tests/ -v      # Run tests to ensure functionality
```

## Best Practices Summary

1. **Always use type hints** for all functions
2. **Write tests first** (TDD approach)
3. **Use async/await** for I/O operations
4. **Follow Ruff linting rules** strictly
5. **Use structured logging** with context
6. **Validate all inputs** with Pydantic
7. **Handle errors gracefully** with proper logging
8. **Use dependency injection** for services
9. **Document all public functions** with docstrings
10. **Let the user control commits** - prepare changes but don't commit unless asked

Remember: **Code quality is not optional. Every line of code should meet these standards.**
