from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    # Basic settings
    PROJECT_NAME: str = "AURA"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS settings
    ALLOWED_HOSTS: str = "http://localhost:3000,http://127.0.0.1:3000"
    
    @property
    def get_allowed_hosts(self) -> List[str]:
        if isinstance(self.ALLOWED_HOSTS, str):
            return [host.strip() for host in self.ALLOWED_HOSTS.split(",")]
        return self.ALLOWED_HOSTS
    
    # Database settings
    DATABASE_URL: Optional[str] = None
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "aura_db"
    
    # Redis settings
    REDIS_URL: str = "redis://localhost:6379"
    
    # AI/ML API Keys
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENROUTER_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    
    # AI Model Settings
    AI_PROVIDER: str = "groq"  # "openai", "openrouter", "groq", or "fallback"
    DEFAULT_AI_MODEL: str = "openai/gpt-oss-20b"  # Groq's available OpenAI model
    MAX_AI_TOKENS: int = 1000
    AI_TEMPERATURE: float = 0.7
    AI_MAX_CONTEXT_MESSAGES: int = 10
    
    # Integration API Keys
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    NOTION_API_KEY: Optional[str] = None
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    
    # Email Settings
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    FROM_EMAIL: Optional[str] = None
    FROM_NAME: str = "AURA Task Manager"
    FRONTEND_URL: str = "http://localhost:3000"
    
    # File upload settings
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: List[str] = ["image/jpeg", "image/png", "image/gif", "audio/wav", "audio/mp3"]
    UPLOAD_FOLDER: str = "uploads"
    
    # NLP Model settings
    SPACY_MODEL: str = "en_core_web_sm"
    WHISPER_MODEL: str = "base"
    
    # Logging settings
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields in .env file


# Create settings instance
settings = Settings()

def get_settings() -> Settings:
    """Get application settings"""
    return settings