from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database import Base, engine
from app.routers import analytics, import_csv, inventory

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Inventory Module API",
    description="Inventory management system with bulk import and analytics",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(inventory.router, prefix="/api/v1", tags=["inventory"])
app.include_router(import_csv.router, prefix="/api/v1", tags=["import"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
