"""Output formatting utilities"""

from rich.console import Console
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from typing import Optional
import re

console = Console()


class Formatter:
    """Format and display output"""
    
    @staticmethod
    def print_code(code: str, language: str = "python", theme: str = "monokai"):
        """Print syntax-highlighted code"""
        syntax = Syntax(code, language, theme=theme, line_numbers=True)
        console.print(syntax)
    
    @staticmethod
    def print_markdown(text: str):
        """Print markdown formatted text"""
        md = Markdown(text)
        console.print(md)
    
    @staticmethod
    def print_panel(content: str, title: Optional[str] = None, border_style: str = "blue"):
        """Print content in a panel"""
        panel = Panel(content, title=title, border_style=border_style)
        console.print(panel)
    
    @staticmethod
    def print_error(message: str):
        """Print error message"""
        console.print(f"[bold red]Error:[/bold red] {message}")
    
    @staticmethod
    def print_success(message: str):
        """Print success message"""
        console.print(f"[bold green]✓[/bold green] {message}")
    
    @staticmethod
    def print_warning(message: str):
        """Print warning message"""
        console.print(f"[bold yellow]⚠[/bold yellow] {message}")
    
    @staticmethod
    def print_info(message: str):
        """Print info message"""
        console.print(f"[bold blue]ℹ[/bold blue] {message}")
    
    @staticmethod
    def format_response(response: str) -> str:
        """Format AI response with code blocks"""
        # Extract code blocks
        code_block_pattern = r'```(\w+)?\n(.*?)```'
        
        def replace_code_block(match):
            language = match.group(1) or "text"
            code = match.group(2)
            return f"\n[CODE BLOCK: {language}]\n{code}\n[/CODE BLOCK]\n"
        
        formatted = re.sub(code_block_pattern, replace_code_block, response, flags=re.DOTALL)
        return formatted
    
    @staticmethod
    def create_table(title: str, columns: list, rows: list) -> Table:
        """Create a rich table"""
        table = Table(title=title, show_header=True, header_style="bold magenta")
        
        for column in columns:
            table.add_column(column)
        
        for row in rows:
            table.add_row(*[str(cell) for cell in row])
        
        return table