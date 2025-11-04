"""Logging utilities"""

import logging
import sys
from rich.logging import RichHandler

# Configure logger
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True, markup=True)]
)

logger = logging.getLogger("groq_cli")
logger.setLevel(logging.INFO)