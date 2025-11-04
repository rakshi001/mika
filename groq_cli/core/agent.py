"""Main agent for Groq CLI"""

import json
import re
from typing import Optional, Dict, Any, List
from groq import Groq
from groq_cli.config.settings import settings
from groq_cli.core.prompts import SystemPrompts
from groq_cli.core.context import ConversationContext
from groq_cli.tools.file_operations import FileOperationsTool
from groq_cli.tools.code_execution import CodeExecutionTool
from groq_cli.utils.logger import logger
from groq_cli.utils.formatter import Formatter


class GroqAgent:
    """Main AI agent powered by Groq"""
    
    def __init__(self, workspace_dir: str = "."):
        # Validate settings
        settings.validate()
        
        # Initialize Groq client
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = settings.groq_model
        
        # Initialize tools
        self.file_tool = FileOperationsTool(workspace_dir)
        self.code_tool = CodeExecutionTool()
        
        # Initialize context
        self.context = ConversationContext(max_history=settings.max_history)
        self.context.set_system_prompt(SystemPrompts.get_full_system_prompt())
        
        # Formatter
        self.formatter = Formatter()
        
        logger.info(f"Initialized GroqAgent with model: {self.model}")
    
    def chat(self, user_message: str) -> str:
        """Send a message and get response"""
        try:
            # Add user message to context
            self.context.add_message("user", user_message)
            
            # Detect if user wants to create files
            file_operations = self._extract_file_operations(user_message)
            
            # Get AI response
            response = self._get_completion()
            
            # Process any tool calls in response
            processed_response = self._process_response(response)
            
            # Add assistant response to context
            self.context.add_message("assistant", processed_response)
            
            return processed_response
        
        except Exception as e:
            error_msg = f"Error during chat: {str(e)}"
            logger.error(error_msg)
            return f"I encountered an error: {str(e)}"
    
    def _get_completion(self) -> str:
        """Get completion from Groq API"""
        try:
            messages = self.context.get_messages_for_api()
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
            )
            
            content = response.choices[0].message.content
            
            # Log token usage if enabled
            if settings.show_tokens and hasattr(response, 'usage'):
                logger.info(f"Tokens used: {response.usage.total_tokens}")
            
            return content
        
        except Exception as e:
            logger.error(f"API call failed: {e}")
            raise
    
    def _extract_file_operations(self, message: str) -> List[Dict[str, Any]]:
        """Extract file operation intents from message"""
        operations = []
        
        # Patterns for common file operations
        create_patterns = [
            r"create (?:a |an )?(.+?)(?:file|app|application|project|component)",
            r"make (?:a |an )?(.+?)(?:file|app|application|project|component)",
            r"build (?:a |an )?(.+?)(?:file|app|application|project|component)",
        ]
        
        for pattern in create_patterns:
            matches = re.findall(pattern, message.lower())
            if matches:
                operations.append({
                    "type": "create",
                    "description": matches[0]
                })
        
        return operations
    
    def _process_response(self, response: str) -> str:
        """Process AI response and execute any embedded commands"""
        # Extract code blocks and file operations
        code_blocks = self._extract_code_blocks(response)
        
        # Process file creation requests
        for block in code_blocks:
            if block.get("filename"):
                self._create_file_from_block(block)
        
        return response
    
    def _extract_code_blocks(self, text: str) -> List[Dict[str, Any]]:
        """Extract code blocks from markdown"""
        pattern = r"```(\w+)?\s*(?:\n|\r\n)(?:(?:file|filename):\s*(.+?)\s*(?:\n|\r\n))?(.*?)```"
        matches = re.findall(pattern, text, re.DOTALL)
        
        blocks = []
        for match in matches:
            language = match[0] or "text"
            filename = match[1].strip() if match[1] else None
            code = match[2].strip()
            
            blocks.append({
                "language": language,
                "filename": filename,
                "code": code
            })
        
        return blocks
    
    def _create_file_from_block(self, block: Dict[str, Any]):
        """Create file from code block"""
        filename = block["filename"]
        content = block["code"]
        
        result = self.file_tool.execute(
            operation="create",
            path=filename,
            content=content
        )
        
        if result["success"]:
            self.formatter.print_success(f"Created file: {filename}")
        else:
            self.formatter.print_error(f"Failed to create {filename}: {result.get('error')}")
    
    def execute_file_operation(self, operation: str, path: str, content: Optional[str] = None) -> Dict[str, Any]:
        """Execute a file operation"""
        return self.file_tool.execute(
            operation=operation,
            path=path,
            content=content
        )
    
    def execute_code(self, language: str, code: str) -> Dict[str, Any]:
        """Execute code"""
        return self.code_tool.execute(
            language=language,
            code=code
        )
    
    def get_created_files(self) -> List[str]:
        """Get list of files created in this session"""
        return self.file_tool.get_created_files()
    
    def get_modified_files(self) -> List[str]:
        """Get list of files modified in this session"""
        return self.file_tool.get_modified_files()
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.context.clear_history()
        logger.info("Conversation history cleared")
    
    def export_conversation(self, filepath: str):
        """Export conversation to JSON file"""
        try:
            conversation_data = self.context.export_conversation()
            conversation_data["created_files"] = self.get_created_files()
            conversation_data["modified_files"] = self.get_modified_files()
            
            with open(filepath, 'w') as f:
                json.dump(conversation_data, f, indent=2)
            
            self.formatter.print_success(f"Conversation exported to {filepath}")
        except Exception as e:
            self.formatter.print_error(f"Failed to export conversation: {e}")