import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "your-groq-api-key-here")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./crm.db")
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    APP_TITLE: str = "AI-First CRM - HCP Module"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"


settings = Settings()
