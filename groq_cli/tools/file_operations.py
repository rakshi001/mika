"""File operations tool"""

import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
from groq_cli.tools.base import Tool
from groq_cli.utils.logger import logger


class FileOperationsTool(Tool):
    """Tool for file system operations"""
    
    def __init__(self, workspace_dir: str = "."):
        super().__init__()
        self.workspace_dir = Path(workspace_dir).resolve()
        self.created_files: List[Path] = []
        self.modified_files: List[Path] = []
    
    def get_description(self) -> str:
        return """File operations tool for creating, reading, updating, and deleting files.
        Supports directory creation and file management."""
    
    def get_parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["create", "read", "update", "delete", "mkdir", "list"],
                    "description": "The operation to perform"
                },
                "path": {
                    "type": "string",
                    "description": "File or directory path"
                },
                "content": {
                    "type": "string",
                    "description": "File content (for create/update operations)"
                }
            },
            "required": ["operation", "path"]
        }
    
    def execute(self, operation: str, path: str, content: Optional[str] = None) -> Dict[str, Any]:
        """Execute file operation"""
        try:
            file_path = self._resolve_path(path)
            
            if operation == "create":
                return self._create_file(file_path, content or "")
            elif operation == "read":
                return self._read_file(file_path)
            elif operation == "update":
                return self._update_file(file_path, content or "")
            elif operation == "delete":
                return self._delete_file(file_path)
            elif operation == "mkdir":
                return self._create_directory(file_path)
            elif operation == "list":
                return self._list_directory(file_path)
            else:
                return {"success": False, "error": f"Unknown operation: {operation}"}
        
        except Exception as e:
            logger.error(f"File operation error: {e}")
            return {"success": False, "error": str(e)}
    
    def _resolve_path(self, path: str) -> Path:
        """Resolve path relative to workspace"""
        resolved = (self.workspace_dir / path).resolve()
        
        # Security check: ensure path is within workspace
        if not str(resolved).startswith(str(self.workspace_dir)):
            raise ValueError(f"Path {path} is outside workspace")
        
        return resolved
    
    def _create_file(self, file_path: Path, content: str) -> Dict[str, Any]:
        """Create a new file"""
        if file_path.exists():
            return {"success": False, "error": f"File {file_path.name} already exists"}
        
        # Create parent directories if needed
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content
        file_path.write_text(content, encoding="utf-8")
        self.created_files.append(file_path)
        
        logger.info(f"Created file: {file_path}")
        return {
            "success": True,
            "message": f"Created {file_path.name}",
            "path": str(file_path.relative_to(self.workspace_dir))
        }
    
    def _read_file(self, file_path: Path) -> Dict[str, Any]:
        """Read file content"""
        if not file_path.exists():
            return {"success": False, "error": f"File {file_path.name} not found"}
        
        if not file_path.is_file():
            return {"success": False, "error": f"{file_path.name} is not a file"}
        
        content = file_path.read_text(encoding="utf-8")
        return {
            "success": True,
            "content": content,
            "path": str(file_path.relative_to(self.workspace_dir))
        }
    
    def _update_file(self, file_path: Path, content: str) -> Dict[str, Any]:
        """Update existing file"""
        if not file_path.exists():
            return {"success": False, "error": f"File {file_path.name} not found"}
        
        # Backup original content
        backup_content = file_path.read_text(encoding="utf-8")
        
        try:
            file_path.write_text(content, encoding="utf-8")
            self.modified_files.append(file_path)
            
            logger.info(f"Updated file: {file_path}")
            return {
                "success": True,
                "message": f"Updated {file_path.name}",
                "path": str(file_path.relative_to(self.workspace_dir))
            }
        except Exception as e:
            # Restore backup on error
            file_path.write_text(backup_content, encoding="utf-8")
            raise e
    
    def _delete_file(self, file_path: Path) -> Dict[str, Any]:
        """Delete file"""
        if not file_path.exists():
            return {"success": False, "error": f"File {file_path.name} not found"}
        
        if file_path.is_file():
            file_path.unlink()
        elif file_path.is_dir():
            shutil.rmtree(file_path)
        
        logger.info(f"Deleted: {file_path}")
        return {
            "success": True,
            "message": f"Deleted {file_path.name}"
        }
    
    def _create_directory(self, dir_path: Path) -> Dict[str, Any]:
        """Create directory"""
        if dir_path.exists():
            return {"success": False, "error": f"Directory {dir_path.name} already exists"}
        
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {dir_path}")
        return {
            "success": True,
            "message": f"Created directory {dir_path.name}",
            "path": str(dir_path.relative_to(self.workspace_dir))
        }
    
    def _list_directory(self, dir_path: Path) -> Dict[str, Any]:
        """List directory contents"""
        if not dir_path.exists():
            return {"success": False, "error": f"Directory {dir_path.name} not found"}
        
        if not dir_path.is_dir():
            return {"success": False, "error": f"{dir_path.name} is not a directory"}
        
        items = []
        for item in dir_path.iterdir():
            items.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else None
            })
        
        return {
            "success": True,
            "items": items,
            "path": str(dir_path.relative_to(self.workspace_dir))
        }
    
    def get_created_files(self) -> List[str]:
        """Get list of created files"""
        return [str(f.relative_to(self.workspace_dir)) for f in self.created_files]
    
    def get_modified_files(self) -> List[str]:
        """Get list of modified files"""
        return [str(f.relative_to(self.workspace_dir)) for f in self.modified_files]