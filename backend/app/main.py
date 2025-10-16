from fastapi import FastAPI

app = FastAPI(title="Hello World API", version="1.0.0")


@app.get("/api/hello")
async def hello():
    """Simple hello endpoint for testing."""
    return {"message": "Hello, World!"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Hello World API is running!"}
