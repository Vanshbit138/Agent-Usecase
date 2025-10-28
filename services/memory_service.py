"""
Memory service for managing conversation history using Redis.
"""
import redis.asyncio as redis
import json
from typing import List, Optional
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class MemoryService:
    """Service for managing conversation memory using Redis."""
    
    def __init__(self):
        """Initialize the memory service."""
        self.redis_client = None
        self.enabled = settings.REDIS_ENABLED
    
    async def connect(self):
        """Connect to Redis."""
        if self.enabled and not self.redis_client:
            try:
                self.redis_client = await redis.from_url(
                    settings.REDIS_URL,
                    encoding="utf-8",
                    decode_responses=True
                )
                logger.info("Connected to Redis")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                self.enabled = False
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis_client:
            await self.redis_client.close()
            self.redis_client = None
    
    async def save_message(self, session_id: str, role: str, content: str, metadata: dict = None):
        """
        Save a message to memory.
        
        Args:
            session_id: Session identifier
            role: Message role (user/assistant)
            content: Message content
            metadata: Optional metadata
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            message = {
                "role": role,
                "content": content,
                "metadata": metadata or {}
            }
            
            key = f"session:{session_id}:messages"
            await self.redis_client.lpush(key, json.dumps(message))
            await self.redis_client.expire(key, settings.SESSION_TIMEOUT)
            
            logger.debug(f"Saved message for session {session_id}")
        except Exception as e:
            logger.error(f"Error saving message: {e}")
    
    async def get_messages(self, session_id: str, limit: int = 50) -> List[dict]:
        """
        Retrieve conversation history.
        
        Args:
            session_id: Session identifier
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of messages
        """
        if not self.enabled or not self.redis_client:
            return []
        
        try:
            key = f"session:{session_id}:messages"
            messages = await self.redis_client.lrange(key, 0, limit - 1)
            
            # Messages are stored in reverse order (newest first), so reverse them
            parsed_messages = []
            for msg in reversed(messages):
                try:
                    parsed = json.loads(msg)
                    parsed_messages.append(parsed)
                except json.JSONDecodeError:
                    continue
            
            logger.debug(f"Retrieved {len(parsed_messages)} messages for session {session_id}")
            return parsed_messages
        except Exception as e:
            logger.error(f"Error retrieving messages: {e}")
            return []
    
    async def save_context(self, session_id: str, context: dict):
        """
        Save context for a session.
        
        Args:
            session_id: Session identifier
            context: Context dictionary
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            key = f"session:{session_id}:context"
            await self.redis_client.setex(
                key,
                settings.SESSION_TIMEOUT,
                json.dumps(context)
            )
            logger.debug(f"Saved context for session {session_id}")
        except Exception as e:
            logger.error(f"Error saving context: {e}")
    
    async def get_context(self, session_id: str) -> Optional[dict]:
        """
        Retrieve context for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Context dictionary or None
        """
        if not self.enabled or not self.redis_client:
            return None
        
        try:
            key = f"session:{session_id}:context"
            data = await self.redis_client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return None
    
    async def clear_session(self, session_id: str):
        """
        Clear all data for a session.
        
        Args:
            session_id: Session identifier
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            await self.redis_client.delete(f"session:{session_id}:messages")
            await self.redis_client.delete(f"session:{session_id}:context")
            logger.debug(f"Cleared session {session_id}")
        except Exception as e:
            logger.error(f"Error clearing session: {e}")


# Global memory service instance
memory_service = MemoryService()

