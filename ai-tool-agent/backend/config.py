import os
from dotenv import load_dotenv

load_dotenv(override=True)

# Google AI Studio (Gemini API) free-tier key: https://aistudio.google.com/apikey
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
# Free-tier models are the Flash family. gemini-2.5-flash is a good default;
# gemini-2.0-flash or gemini-flash-lite are lighter/faster alternatives with
# higher free-tier rate limits if you hit quota errors.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agent.db")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
