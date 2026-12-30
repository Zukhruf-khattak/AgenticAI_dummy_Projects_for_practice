from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import DATABASE_URL
from backend.database.connection import Base, engine, SessionLocal
from backend.database.models import Property
from backend.api.routes.properties import router as properties_router
from backend.api.routes.chat import router as chat_router

logger = logging.getLogger(__name__)


def _ensure_sqlite_seeded() -> None:
    """Create tables and seed synthetic KPK properties if SQLite DB is empty."""
    if not DATABASE_URL.startswith("sqlite") or engine is None or SessionLocal is None:
        return
    try:
        Base.metadata.create_all(bind=engine)
        session = SessionLocal()
        try:
            if session.query(Property).count() == 0:
                from backend.database.seed import seed_properties

                inserted = seed_properties(session=session, engine_to_use=engine)
                logger.info("Seeded %d synthetic properties into SQLite.", inserted)
        finally:
            session.close()
    except Exception as exc:
        logger.warning("Automatic SQLite seeding skipped: %s", exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _ensure_sqlite_seeded()
    yield


app = FastAPI(
    title="AI Property Assistant for KPK API",
    description="Backend API foundation for KPK Property Assistant with database, search endpoints, and Agent chat",
    version="0.1.0",
    lifespan=lifespan,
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
