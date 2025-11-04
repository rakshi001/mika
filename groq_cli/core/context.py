"""Conversation context management"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Message:
    """Represents a conversation message"""
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConversationContext:
    """Manages conversation history and context"""
    
    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.messages: List[Message] = []
        self.system_prompt: Optional[str] = None
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def set_system_prompt(self, prompt: str):
        """Set the system prompt"""
        self.system_prompt = prompt
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a message to the conversation"""
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.messages.append(message)
        
        # Maintain max history
        if len(self.messages) > self.max_history:
            # Keep system message and trim oldest user/assistant messages
            self.messages = self.messages[-self.max_history:]
    
    def get_messages_for_api(self) -> List[Dict[str, str]]:
        """Get messages formatted for API call"""
        api_messages = []
        
        if self.system_prompt:
            api_messages.append({
                "role": "system",
                "content": self.system_prompt
            })
        
        for msg in self.messages:
            api_messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        return api_messages
    
    def clear_history(self):
        """Clear conversation history"""
        self.messages.clear()
    
    def get_last_n_messages(self, n: int) -> List[Message]:
        """Get last n messages"""
        return self.messages[-n:] if n > 0 else self.messages
    
    def count_messages(self) -> int:
        """Get total message count"""
        return len(self.messages)
    
    def export_conversation(self) -> Dict[str, Any]:
        """Export conversation to dictionary"""
        return {
            "session_id": self.session_id,
            "system_prompt": self.system_prompt,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "metadata": msg.metadata
                }
                for msg in self.messages
            ]
        }