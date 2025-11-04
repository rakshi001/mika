"""Groq CLI - AI-Powered Coding Assistant"""

__version__ = "1.0.0"
__author__ = "Your Name"
__license__ = "MIT"

from groq_cli.core.agent import GroqAgent
from groq_cli.config.settings import Settings

__all__ = ["GroqAgent", "Settings"]