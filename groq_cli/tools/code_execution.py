"""Code execution tool (for safe demonstration purposes)"""

import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional
from groq_cli.tools.base import Tool
from groq_cli.utils.logger import logger


class CodeExecutionTool(Tool):
    """Tool for executing code safely (limited scope)"""
    
    def __init__(self):
        super().__init__()
        self.execution_timeout = 10  # seconds
    
    def get_description(self) -> str:
        return """Execute code in a safe environment. Supports Python, JavaScript, and shell scripts.
        Use this to test code snippets or run simple commands."""
    
    def get_parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "language": {
                    "type": "string",
                    "enum": ["python", "javascript", "bash"],
                    "description": "Programming language"
                },
                "code": {
                    "type": "string",
                    "description": "Code to execute"
                }
            },
            "required": ["language", "code"]
        }
    
    def execute(self, language: str, code: str) -> Dict[str, Any]:
        """Execute code in specified language"""
        try:
            if language == "python":
                return self._execute_python(code)
            elif language == "javascript":
                return self._execute_javascript(code)
            elif language == "bash":
                return self._execute_bash(code)
            else:
                return {"success": False, "error": f"Unsupported language: {language}"}
        
        except Exception as e:
            logger.error(f"Code execution error: {e}")
            return {"success": False, "error": str(e)}
    
    def _execute_python(self, code: str) -> Dict[str, Any]:
        """Execute Python code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                ['python3', temp_file],
                capture_output=True,
                text=True,
                timeout=self.execution_timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        finally:
            Path(temp_file).unlink()
    
    def _execute_javascript(self, code: str) -> Dict[str, Any]:
        """Execute JavaScript code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                ['node', temp_file],
                capture_output=True,
                text=True,
                timeout=self.execution_timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        finally:
            Path(temp_file).unlink()
    
    def _execute_bash(self, code: str) -> Dict[str, Any]:
        """Execute Bash code"""
        try:
            result = subprocess.run(
                code,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.execution_timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Execution timed out after {self.execution_timeout} seconds"
            }