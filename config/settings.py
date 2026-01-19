"""
Configuration settings for VidIQ Clone
Semua konfigurasi aplikasi ada di sini
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables dari file .env
load_dotenv()

# === BASE CONFIGURATION ===
class Settings:
    """Main application settings"""
    
    # Project paths
    BASE_DIR = Path(__file__).parent.parent
    LOGS_DIR = BASE_DIR / "logs"
    CACHE_DIR = BASE_DIR / "cache"
    
    # Buat folder jika belum ada
    LOGS_DIR.mkdir(exist_ok=True)
    CACHE_DIR.mkdir(exist_ok=True)
    
    # === API Configuration ===
    YOUTUBE_API_BASE_URL = "https://www.googleapis.com/youtube/v3"
    GEMINI_API_MODEL = "gemini-pro"
    
    # === Security ===
    # Ambil dari environment variable atau generate baru
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", None)
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    
    # === Cache Configuration ===
    CACHE_DB_PATH = str(CACHE_DIR / "vidiq_cache.db")
    CACHE_DEFAULT_TTL = 3600  # 1 hour in seconds
    CACHE_MAX_SIZE_MB = 100  # Maximum cache size
    
    # === Rate Limiting ===
    RATE_LIMIT_CALLS_PER_MINUTE = 30
    RATE_LIMIT_CALLS_PER_HOUR = 500
    API_RETRY_ATTEMPTS = 3
    API_RETRY_WAIT_MIN = 2  # seconds
    API_RETRY_WAIT_MAX = 10  # seconds
    
    # === YouTube API Limits ===
    YOUTUBE_MAX_RESULTS = 50  # Max per request
    YOUTUBE_DAILY_QUOTA = 10000  # Free tier
    
    # === Logging ===
    LOG_FILE = str(LOGS_DIR / "vidiq.log")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # === Performance ===
    ASYNC_WORKERS = 4  # Number of async workers
    BATCH_SIZE = 50  # Batch size for processing
    
    # === UI Settings ===
    PAGE_SIZE_DEFAULT = 10  # Items per page
    STREAMLIT_THEME = "dark"
    
    # === Feature Flags ===
    ENABLE_CACHING = True
    ENABLE_ANALYTICS = True
    ENABLE_RATE_LIMITING = True
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        errors = []
        
        if not cls.ENCRYPTION_KEY:
            errors.append("⚠️ ENCRYPTION_KEY not set in .env file")
        
        if cls.RATE_LIMIT_CALLS_PER_MINUTE > 100:
            errors.append("⚠️ Rate limit too high, may cause issues")
        
        return errors

# Create global settings instance
settings = Settings()

# Validate on import
validation_errors = settings.validate()
if validation_errors:
    print("\n🔧 Configuration Warnings:")
    for error in validation_errors:
        print(f"  {error}")
    print()