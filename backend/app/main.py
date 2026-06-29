import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .api import auth, products, drafts, carbon, ocr
from .settings import get_cors_origins
from .tasks.crawler import start_scheduler

logger = logging.getLogger(__name__)

# Create database tables (SQLite/PostgreSQL)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Greens B2B ESG Procurement Platform API",
    description="Backend API for B2B green product purchasing, approval workflow, and Scope 3 carbon simulation",
    version="1.0.0"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under /api
app.include_router(auth.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(drafts.router, prefix="/api")
app.include_router(carbon.router, prefix="/api")
app.include_router(ocr.router, prefix="/api")

@app.on_event("startup")
def on_startup():
    try:
        start_scheduler()
    except Exception:
        logger.exception("Background scheduler failed to start")

@app.get("/")
def read_root():
    return {"message": "Welcome to Greens ESG B2B Procurement API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
