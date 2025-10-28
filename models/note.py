"""
Note model and schemas.
"""
from sqlalchemy import Column, String, Text, DateTime, Integer, text
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from database.base import Base


class Note(Base):
    """Note SQLAlchemy model."""
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(50), nullable=False, index=True)
    account_id = Column(String(50), nullable=True, index=True)
    facility_id = Column(String(50), nullable=True, index=True)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=text("now()"))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Note(id={self.id}, user_id={self.user_id}, created_at={self.created_at})>"


# Pydantic schemas
class NoteBase(BaseModel):
    """Base note schema."""
    content: str
    account_id: Optional[str] = None
    facility_id: Optional[str] = None


class NoteCreate(NoteBase):
    """Schema for creating a note."""
    pass


class NoteResponse(NoteBase):
    """Schema for note response."""
    id: int
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class NotesFilter(BaseModel):
    """Schema for filtering notes."""
    user_id: Optional[str] = None
    account_id: Optional[str] = None
    facility_id: Optional[str] = None
    limit: Optional[int] = 10

