"""Configuration settings for Groq CLI"""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    """Application settings"""
    
    # API Configuration
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # Model Parameters
    max_tokens: int = int(os.getenv("MAX_TOKENS", "8000"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.7"))
    
    # CLI Configuration
    max_history: int = 50
    auto_save: bool = True
    show_tokens: bool = False
    
    # File Operations
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: tuple = (
        ".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css",
        ".json", ".md", ".txt", ".yaml", ".yml", ".toml",
        ".sh", ".bash", ".go", ".rs", ".java", ".c", ".cpp",
        ".h", ".hpp", ".rb", ".php", ".swift", ".kt"
    )
    
    def validate(self) -> bool:
        """Validate settings"""
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is required. Please set it in .env file")
        return True


# Global settings instance
settings = Settings()