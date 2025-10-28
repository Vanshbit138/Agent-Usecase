"""
Facility model and schemas.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, text
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from database.base import Base


class Facility(Base):
    """Facility SQLAlchemy model."""
    __tablename__ = "facilities"
    
    facility_id = Column(String(50), primary_key=True)
    account_id = Column(String(50), ForeignKey("accounts.account_id"), nullable=False)
    name = Column(String(200), nullable=False)
    status = Column(String(50), nullable=False)
    medical_license = Column(String(100))
    license_status = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow, server_default=text("now()"))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    account = relationship("Account", back_populates="facilities")
    
    def __repr__(self):
        return f"<Facility(facility_id={self.facility_id}, name={self.name}, status={self.status})>"


# Pydantic schemas
class FacilityBase(BaseModel):
    """Base facility schema."""
    facility_id: str
    account_id: str
    name: str
    status: str
    medical_license: Optional[str] = None
    license_status: Optional[str] = None


class FacilityCreate(FacilityBase):
    """Schema for creating a facility."""
    pass


class FacilityResponse(FacilityBase):
    """Schema for facility response."""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

