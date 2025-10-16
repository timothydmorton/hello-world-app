"""FastAPI application factory and main entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from .settings import Settings, get_settings

# Application version - derived from code, not environment
__version__ = "1.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan context manager.
    
    Handles startup and shutdown events for the FastAPI application.
    Validates configuration and performs any necessary initialization.
    
    Args:
        app: FastAPI application instance
        
    Yields:
        None: Control to the application
        
    Raises:
        ValidationError: If configuration validation fails during startup
    """
    # Startup
    settings = get_settings()
    
    # Validate critical configuration
    if not settings.debug and not settings.cors_origins:
        raise ValueError("CORS origins must be configured in production (DEBUG=False)")
    
    # Log configuration (in a real app, you'd use proper logging)
    print(f"Starting {settings.app_name} v{__version__}")
    print(f"Debug mode: {settings.debug}")
    print(f"CORS origins: {[str(origin) for origin in settings.cors_origins]}")
    
    yield
    
    # Shutdown
    print(f"Shutting down {settings.app_name}")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure FastAPI application.
    
    Args:
        settings: Optional settings instance. If None, uses get_settings()
        
    Returns:
        FastAPI: Configured FastAPI application instance
    """
    if settings is None:
        settings = get_settings()
    
    # Create FastAPI app with settings
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        debug=settings.debug,
        lifespan=lifespan,
    )
    
    # Add CORS middleware
    from fastapi.middleware.cors import CORSMiddleware
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.cors_origins],
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=settings.cors_allow_methods,
        allow_headers=settings.cors_allow_headers,
    )
    
    # Define routes
    @app.get("/api/hello")
    async def hello():
        """Simple hello endpoint for testing."""
        return {"message": "Hello, World!"}
    
    @app.get("/")
    async def root():
        """Root endpoint."""
        return {"message": "Hello World API is running!"}
    
    return app


# Create app instance for production/uvicorn
app = create_app()
