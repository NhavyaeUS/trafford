from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    gemini_api_key: str  
    gemini_api_key_2: Optional[str] = None
    gemini_api_key_3: Optional[str] = None
    tavily_api_key: str
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"

settings = Settings()