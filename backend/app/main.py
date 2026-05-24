from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .api import auth, products, drafts, carbon, ocr
from .tasks.crawler import start_scheduler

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
    allow_origins=["*"],  # For development, allow all origins. Can be restricted to Vite port.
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
    # Start the APScheduler database sync scheduler on startup
    start_scheduler()

@app.get("/")
def read_root():
    return {"message": "Welcome to Greens ESG B2B Procurement API", "docs": "/docs"}
