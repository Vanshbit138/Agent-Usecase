"""
Account model and schemas.
"""
from sqlalchemy import Column, String, DateTime, Boolean, text
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from database.base import Base


class Account(Base):
    """Account SQLAlchemy model."""
    __tablename__ = "accounts"
    
    account_id = Column(String(50), primary_key=True)
    name = Column(String(200), nullable=False)
    status = Column(String(50), nullable=False)
    tier = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow, server_default=text("now()"))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    facilities = relationship("Facility", back_populates="account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Account(account_id={self.account_id}, name={self.name}, status={self.status})>"


# Pydantic schemas
class AccountBase(BaseModel):
    """Base account schema."""
    account_id: str
    name: str
    status: str
    tier: Optional[str] = None


class AccountCreate(AccountBase):
    """Schema for creating an account."""
    pass


class AccountResponse(AccountBase):
    """Schema for account response."""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class AccountDetailResponse(AccountResponse):
    """Schema for account with facilities."""
    facilities: list = []

