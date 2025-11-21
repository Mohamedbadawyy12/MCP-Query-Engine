import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
    DB_PATH = "shop.db"
    PYTHON_EXECUTABLE = sys.executable
    MCP_SERVER_SCRIPT = "src/server/main.py"

    @classmethod
    def validate(cls):
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is missing from environment variables.")
        if not os.path.exists(cls.DB_PATH):
            raise FileNotFoundError(f"Database file not found at {cls.DB_PATH}")
