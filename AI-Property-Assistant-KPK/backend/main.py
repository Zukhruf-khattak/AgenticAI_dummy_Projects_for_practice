from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.api.routes.properties import router as properties_router
from backend.api.routes.chat import router as chat_router

app = FastAPI(
    title="AI Property Assistant for KPK API",
    description="Backend API foundation for KPK Property Assistant with database, search endpoints, and Agent chat",
    version="0.1.0",
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(properties_router)
app.include_router(chat_router)


class HealthResponse(BaseModel):
    status: str
    message: str


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """Health check endpoint to verify backend status."""
    return HealthResponse(
        status="ok",
        message="AI Property Assistant API is running",
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
