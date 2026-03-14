import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Shoe Store POS System"
    MONGODB_URI: str = "mongodb://127.0.0.1:27017/shoe-store-pos"
    JWT_SECRET: str = "your-super-secret-jwt-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
