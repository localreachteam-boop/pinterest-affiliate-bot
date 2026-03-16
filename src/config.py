import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class Config:
    """Centralized configuration for Maziwa Engine."""
    
    # GitHub & System
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    SSH_KEY_PATH = os.path.expanduser("~/.ssh/github_maziwa")
    
    # Platform Credentials
    PINTEREST_EMAIL = os.getenv("PINTEREST_EMAIL")
    PINTEREST_PASSWORD = os.getenv("PINTEREST_PASSWORD")
    PINTEREST_USERNAME = os.getenv("PINTEREST_USERNAME", "Alula_Stores")
    
    TIKTOK_USERNAME = os.getenv("TIKTOK_USERNAME")
    TIKTOK_PASSWORD = os.getenv("TIKTOK_PASSWORD")
    
    LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
    LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")
    
    LINKTREE_USERNAME = os.getenv("LINKTREE_USERNAME")
    LINKTREE_PASSWORD = os.getenv("LINKTREE_PASSWORD")
    
    # AI APIs
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    
    # Amazon
    AMAZON_ASSOCIATE_ID = os.getenv("AMAZON_ASSOCIATE_ID", "alula0a-20")
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    MEMORY_DIR = os.path.join(BASE_DIR, "memory")
    SESSIONS_DIR = os.path.join(BASE_DIR, "sessions")
    DOWNLOAD_PATH = os.getenv("DOWNLOAD_PATH", "./downloads")
    
    # Settings
    HEADLESS_BROWSER = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
    
    @classmethod
    def validate(cls):
        """Ensure critical config exists."""
        required = ["PINTEREST_EMAIL", "GOOGLE_API_KEY", "AMAZON_ASSOCIATE_ID"]
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            print(f"⚠️ Missing critical configuration: {', '.join(missing)}")
            return False
        return True
