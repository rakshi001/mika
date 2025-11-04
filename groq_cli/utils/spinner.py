"""Spinner utility for loading states"""

from rich.console import Console
from rich.spinner import Spinner as RichSpinner
from contextlib import contextmanager

console = Console()


@contextmanager
def Spinner(text: str = "Processing..."):
    """Context manager for spinner"""
    with console.status(f"[bold blue]{text}", spinner="dots") as status:
        try:
            yield status
        finally:
            pass