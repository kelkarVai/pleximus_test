import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "AI Tool Agent"
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agent.db")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
    REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))

settings = Settings()