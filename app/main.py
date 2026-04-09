import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, SessionLocal, engine
from app.routers import categories, expenses, insights
from app.services.category_service import seed_default_categories

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Expense Tracker AI...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_default_categories(db)
    finally:
        db.close()
    logger.info("Database initialized with default categories.")
    yield
    logger.info("Shutting down Expense Tracker AI.")


app = FastAPI(
    title="Expense Tracker AI",
    description=(
        "AI-powered expense tracking API with smart categorization, "
        "spending insights, and natural language expense parsing."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(expenses.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(insights.router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "name": "Expense Tracker AI",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
