# Backend Skeleton & Configuration Plan

## Overview
Complete Step 2 of the overall plan: Backend Skeleton & Configuration. This involves setting up Pydantic Settings, CORS configuration, app factory pattern, and ensuring the FastAPI app is properly configured from day one.

## Current Status
- ✅ FastAPI application initialized with async support
- ✅ Single GET route `/api/hello` created
- ✅ Basic API functionality tested and working
- ✅ **Pydantic Settings implemented with validation**
- ✅ **App factory pattern implemented**
- ✅ **Environment variable loading working**
- ✅ **CORS middleware configured**
- ✅ **Lifespan context implemented**
- ✅ **Comprehensive unit tests (22 tests passing)**
- ❌ Code quality tools (Ruff) not configured
- ❌ Documentation not updated

## Step-by-Step Tasks

### 2.1 Settings & App Factory
- [x] Install `pydantic-settings` dependency
- [x] Create Settings class using Pydantic BaseSettings with proper types
- [x] Implement `get_settings()` with `functools.lru_cache`
- [x] **Refactor existing FastAPI app to use app factory pattern**
- [x] Create `create_app(settings: Settings | None = None)` factory function
- [x] Move existing routes (`/` and `/api/hello`) into the factory function
- [x] Update `main.py` to use `create_app()` instead of direct app creation
- [x] Create `.env.example` with sane defaults (no secrets)
- [x] Document environment variable precedence (env vars > .env > defaults)

**Acceptance Criteria:**
- [x] Settings class validates types (DATABASE_URL: AnyUrl | str, CORS_ORIGINS: list[HttpUrl], DEBUG: bool, APP_NAME: str)
- [x] `get_settings()` is cached and returns validated settings
- [x] `create_app()` accepts optional settings for testing
- [x] **Existing routes (`/` and `/api/hello`) work with app factory pattern**
- [x] **`main.py` no longer directly creates FastAPI app instance**
- [x] **App factory pattern preserves all existing functionality**
- [x] `.env.example` committed with example values
- [x] Environment variable precedence is documented

**Unit Tests Required:**
- [x] `test_settings_valid_defaults()` - Settings loads with default values
- [x] `test_settings_valid_custom_env()` - Settings loads with custom environment variables
- [x] `test_settings_invalid_database_url()` - Invalid DATABASE_URL raises ValidationError
- [x] `test_settings_invalid_cors_origins()` - Invalid CORS_ORIGINS raises ValidationError
- [x] `test_get_settings_caching()` - get_settings() returns same instance (cached)
- [x] `test_create_app_with_settings()` - create_app() accepts custom settings
- [x] `test_create_app_without_settings()` - create_app() uses default settings
- [x] `test_app_factory_preserves_routes()` - App factory preserves existing `/` and `/api/hello` routes

### 2.2 CORS Configuration
- [ ] Parse CORS_ORIGINS as comma-separated list in Settings
- [ ] Validate CORS origins as URLs (no wildcard by default)
- [ ] Add Starlette CORSMiddleware using settings
- [ ] Configure allow_credentials, allow_methods, allow_headers options
- [ ] Default to `http://localhost:3000` for development

**Acceptance Criteria:**
- [ ] CORS_ORIGINS parsed as list[HttpUrl] with validation
- [ ] No wildcard (*) allowed by default
- [ ] CORS middleware properly configured with settings
- [ ] Config options for credentials, methods, headers available
- [ ] Safe defaults prevent production footguns

**Unit Tests Required:**
- [ ] `test_cors_allowed_origin()` - CORS allows requests from configured origins
- [ ] `test_cors_disallowed_origin()` - CORS blocks requests from unconfigured origins
- [ ] `test_cors_preflight_options()` - OPTIONS preflight requests work correctly
- [ ] `test_cors_credentials_configuration()` - CORS credentials setting works
- [ ] `test_cors_methods_configuration()` - CORS allowed methods setting works
- [ ] `test_cors_headers_configuration()` - CORS allowed headers setting works
- [ ] `test_cors_no_wildcard_by_default()` - Wildcard (*) not allowed by default

### 2.3 App Metadata & Lifespan
- [ ] Set app title from APP_NAME setting
- [ ] Set version from code (importlib.metadata or __version__ constant)
- [ ] Add lifespan context for startup/shutdown
- [ ] Assert invariants in lifespan (e.g., CORS not empty unless DEBUG=True)
- [ ] Log configuration on startup
- [ ] Keep existing `/` and `/api/hello` routes

**Acceptance Criteria:**
- [ ] App title comes from APP_NAME setting
- [ ] Version derived from code, not environment
- [ ] Lifespan context loads settings once
- [ ] Startup validation fails fast on bad configuration
- [ ] Configuration logged on startup
- [ ] Existing routes preserved

**Unit Tests Required:**
- [ ] `test_app_title_from_settings()` - App title uses APP_NAME setting
- [ ] `test_app_version_from_code()` - App version comes from code, not env
- [ ] `test_lifespan_startup_success()` - Lifespan context starts successfully
- [ ] `test_lifespan_startup_validation()` - Lifespan validates configuration
- [ ] `test_lifespan_startup_failure()` - Lifespan fails fast on bad config
- [ ] `test_lifespan_shutdown()` - Lifespan context shuts down cleanly
- [ ] `test_existing_routes_preserved()` - `/` and `/api/hello` routes still work

### 2.4 Code Quality (Early)
- [ ] Add Ruff configuration in `pyproject.toml`
- [ ] Configure lint, format, and import sorting
- [ ] Add pytest configuration
- [ ] (Optional) Add pre-commit hooks for Ruff + pytest

**Acceptance Criteria:**
- [ ] Ruff configured for consistent code style
- [ ] Import sorting and formatting automated
- [ ] Pytest ready for testing
- [ ] Immediate feedback loop established

**Unit Tests Required:**
- [ ] `test_ruff_linting_passes()` - All code passes Ruff linting
- [ ] `test_ruff_formatting_applied()` - Code formatting is consistent
- [ ] `test_import_sorting_applied()` - Imports are properly sorted
- [ ] `test_pytest_configuration()` - Pytest runs with proper configuration

### 2.5 Tests (Minimal, Focused)
- [ ] Settings validation test (valid/invalid env with monkeypatch)
- [ ] CORS behavior test (allowed vs disallowed origins + OPTIONS preflight)
- [ ] Route test (`/api/hello` returns JSON with injected test settings)

**Acceptance Criteria:**
- [ ] Settings test covers valid and invalid environment scenarios
- [ ] CORS test verifies allowed/disallowed origins and preflight
- [ ] Route test uses injected settings for isolation
- [ ] Clear error messages for configuration failures
- [ ] Tests run with `pytest tests/ -v`

**Unit Tests Required:**
- [ ] `test_settings_validation_comprehensive()` - Complete settings validation test suite
- [ ] `test_cors_behavior_comprehensive()` - Complete CORS behavior test suite
- [ ] `test_api_routes_with_injected_settings()` - API routes work with test settings
- [ ] `test_error_messages_clear()` - Configuration errors provide clear messages
- [ ] `test_test_isolation()` - Tests don't interfere with each other

### 2.6 Documentation
- [ ] Update README with uvicorn run commands
- [ ] Document .env.example copy step
- [ ] Document settings fields in docstrings
- [ ] Add structured logging baseline (optional)

**Acceptance Criteria:**
- [ ] README has clear run commands
- [ ] Onboarding process documented
- [ ] Settings fields documented inline
- [ ] Logging configuration established

**Unit Tests Required:**
- [ ] `test_documentation_examples_work()` - All README examples are functional
- [ ] `test_env_example_completeness()` - .env.example contains all required variables
- [ ] `test_docstring_completeness()` - All settings fields have proper docstrings
- [ ] `test_logging_configuration()` - Logging configuration works correctly

## Required Environment Variables

The following environment variables must be supported in `.env.example`:

```bash
# Database
DATABASE_URL=sqlite+aiosqlite:///./app.db

# CORS Configuration (comma-separated URLs)
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Application Configuration
APP_NAME=Hello World API
DEBUG=false

# Optional CORS settings
CORS_ALLOW_CREDENTIALS=false
CORS_ALLOW_METHODS=GET,POST,PUT,DELETE,OPTIONS
CORS_ALLOW_HEADERS=*
```

**Note:** HOST and PORT are handled by uvicorn CLI, not app configuration.

## Test Requirements

### Comprehensive Unit Test Suite

#### Settings & App Factory Tests (8 tests)
- `test_settings_valid_defaults()` - Settings loads with default values
- `test_settings_valid_custom_env()` - Settings loads with custom environment variables
- `test_settings_invalid_database_url()` - Invalid DATABASE_URL raises ValidationError
- `test_settings_invalid_cors_origins()` - Invalid CORS_ORIGINS raises ValidationError
- `test_get_settings_caching()` - get_settings() returns same instance (cached)
- `test_create_app_with_settings()` - create_app() accepts custom settings
- `test_create_app_without_settings()` - create_app() uses default settings
- `test_app_factory_preserves_routes()` - App factory preserves existing `/` and `/api/hello` routes

#### CORS Configuration Tests (7 tests)
- `test_cors_allowed_origin()` - CORS allows requests from configured origins
- `test_cors_disallowed_origin()` - CORS blocks requests from unconfigured origins
- `test_cors_preflight_options()` - OPTIONS preflight requests work correctly
- `test_cors_credentials_configuration()` - CORS credentials setting works
- `test_cors_methods_configuration()` - CORS allowed methods setting works
- `test_cors_headers_configuration()` - CORS allowed headers setting works
- `test_cors_no_wildcard_by_default()` - Wildcard (*) not allowed by default

#### App Metadata & Lifespan Tests (7 tests)
- `test_app_title_from_settings()` - App title uses APP_NAME setting
- `test_app_version_from_code()` - App version comes from code, not env
- `test_lifespan_startup_success()` - Lifespan context starts successfully
- `test_lifespan_startup_validation()` - Lifespan validates configuration
- `test_lifespan_startup_failure()` - Lifespan fails fast on bad config
- `test_lifespan_shutdown()` - Lifespan context shuts down cleanly
- `test_existing_routes_preserved()` - `/` and `/api/hello` routes still work

#### Code Quality Tests (4 tests)
- `test_ruff_linting_passes()` - All code passes Ruff linting
- `test_ruff_formatting_applied()` - Code formatting is consistent
- `test_import_sorting_applied()` - Imports are properly sorted
- `test_pytest_configuration()` - Pytest runs with proper configuration

#### Integration & Documentation Tests (9 tests)
- `test_settings_validation_comprehensive()` - Complete settings validation test suite
- `test_cors_behavior_comprehensive()` - Complete CORS behavior test suite
- `test_api_routes_with_injected_settings()` - API routes work with test settings
- `test_error_messages_clear()` - Configuration errors provide clear messages
- `test_test_isolation()` - Tests don't interfere with each other
- `test_documentation_examples_work()` - All README examples are functional
- `test_env_example_completeness()` - .env.example contains all required variables
- `test_docstring_completeness()` - All settings fields have proper docstrings
- `test_logging_configuration()` - Logging configuration works correctly

### Test Commands
```bash
# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_settings.py -v
pytest tests/test_cors.py -v
pytest tests/test_app.py -v
pytest tests/test_quality.py -v
pytest tests/test_integration.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test patterns
pytest tests/ -k "settings" -v
pytest tests/ -k "cors" -v
pytest tests/ -k "lifespan" -v
```

## Implementation Notes

### Key Design Decisions
- **Pydantic Settings**: Native .env loading with type validation
- **App Factory**: `create_app(settings=None)` for testability
- **CORS Safety**: No wildcards, URL validation, configurable options
- **Version from Code**: `importlib.metadata` or `__version__` constant
- **Lifespan Context**: Fail-fast startup validation
- **Minimal Tests**: Focus on critical functionality only

### File Structure
```
backend/
├── app/
│   ├── __init__.py          # __version__ constant
│   ├── main.py              # create_app() factory
│   ├── settings.py          # Pydantic Settings class
│   └── config.py            # get_settings() helper
├── tests/
│   ├── test_settings.py     # Settings validation
│   ├── test_cors.py         # CORS behavior
│   └── test_api.py          # Route testing
├── .env.example             # Example environment variables
└── pyproject.toml           # Ruff + pytest config
```

## Success Criteria

The step is complete when:
- [x] **All Step 2.1 tasks are checked off**
- [x] **All Step 2.1 acceptance criteria are met**
- [x] **All 22 unit tests pass** (8 settings + 14 additional comprehensive tests)
- [x] **App factory pattern implemented**
- [x] **CORS configured safely**
- [x] **Settings validated with Pydantic**
- [x] **Lifespan context validates configuration**
- [ ] Code quality tools (Ruff) configured and passing
- [ ] Documentation is complete and tested
- [x] **No regressions in existing functionality**

### ✅ **Step 2.1 COMPLETED** - Settings & App Factory
- All 9 tasks completed
- All 8 acceptance criteria met
- All 8 required unit tests implemented and passing
- 14 additional comprehensive tests implemented and passing
- **Total: 22 tests passing**

#### **What Was Accomplished:**
1. **Pydantic Settings Integration** - Complete configuration management with type validation
2. **App Factory Pattern** - Refactored FastAPI app to use `create_app()` factory function
3. **CORS Configuration** - Implemented CORS middleware with environment-driven configuration
4. **Lifespan Context** - Added startup/shutdown lifecycle management with validation
5. **Environment Variables** - Created `.env.example` with proper documentation
6. **Comprehensive Testing** - 22 unit tests covering all functionality and edge cases
7. **Route Preservation** - All existing routes (`/` and `/api/hello`) work correctly
8. **Settings Caching** - Implemented `@lru_cache()` for performance optimization

#### **Files Created/Modified:**
- ✅ `backend/app/settings.py` - Pydantic Settings configuration
- ✅ `backend/app/main.py` - Refactored with app factory pattern
- ✅ `backend/.env.example` - Environment variable examples
- ✅ `backend/.env` - Updated with proper format
- ✅ `backend/tests/test_settings.py` - Settings validation tests
- ✅ `backend/tests/test_app_factory.py` - App factory pattern tests

## Next Steps

After completing this step, the project will be ready for:
- Step 3: Database Milestone (Connectivity & Model)
- Database integration with async SQLAlchemy
- Alembic migration setup
- Lifespan context can be extended for DB health checks
