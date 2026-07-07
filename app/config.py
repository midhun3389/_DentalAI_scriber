"""
Module configuration file for application settings.

Loads environment variables from the .env file using python-dotenv
and parses them for application-wide settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of the project (ai_scriber/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Explicitly load .env file from base directory
load_dotenv(dotenv_path=BASE_DIR / ".env")


class Settings:
    """
    Application settings class to retrieve and type-cast configurations.
    """

    def __init__(self) -> None:
        self.APP_ENV: str = os.getenv("APP_ENV", "development")
        self.LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
        self.HOST: str = os.getenv("HOST", "0.0.0.0")
        
        try:
            self.PORT: int = int(os.getenv("PORT", "8000"))
        except ValueError:
            self.PORT = 8000

        # Grok (xAI) Configuration
        self.GROK_API_KEY: str = os.getenv("GROK_API_KEY", "")
        self.GROK_MODEL: str = os.getenv("GROK_MODEL", "grok-beta")
        self.GROK_BASE_URL: str = os.getenv("GROK_BASE_URL", "https://api.x.ai/v1")


# Global configuration object instance
settings = Settings()
