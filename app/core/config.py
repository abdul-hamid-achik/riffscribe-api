"""Configuration settings for the API"""

from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, field_validator


class Settings(BaseSettings):
    # Project Info
    PROJECT_NAME: str = "RiffScribe API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Server
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = ["http://localhost:3000", "http://localhost:8000"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_AUDIO_EXTENSIONS: List[str] = [".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac"]
    
    # Processing
    TEMP_DIR: str = "/tmp/riffscribe"
    CLEANUP_INTERVAL: int = 3600  # 1 hour
    MAX_PROCESSING_TIME: int = 300  # 5 minutes
    
    # Audio Analysis
    DEFAULT_SAMPLE_RATE: int = 44100
    DEFAULT_TEMPO: int = 120
    MIN_NOTE_DURATION: float = 0.05  # 50ms
    
    # Export Formats
    EXPORT_FORMATS: List[str] = ["musicxml", "gp5", "midi", "ascii", "pdf"]
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)


settings = Settings()