"""
AI-First CRM — HCP Module
FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.database import engine, Base
from app.api.routes import router

# Create all database tables on startup
from app.models.interaction import Interaction, Material, Sample  # noqa: F401


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_TITLE,
        description="AI-powered CRM for logging HCP interactions with natural language processing",
        version="1.0.0",
    )

    # CORS middleware for React frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(router)

    @app.on_event("startup")
    def on_startup():
        """Create database tables if they don't exist."""
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
        print(f"🤖 AI Model: {settings.LLM_MODEL}")
        print(f"📡 CORS Origins: {settings.CORS_ORIGINS}")

    @app.get("/")
    def root():
        return {
            "app": settings.APP_TITLE,
            "status": "running",
            "docs": "/docs",
        }

    return app


app = create_app()
