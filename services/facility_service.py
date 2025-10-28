"""
Facility service for business logic.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.facility import Facility
from core.exceptions import FacilityNotFound
import logging

logger = logging.getLogger(__name__)


async def get_facility_by_id(facility_id: str, db: AsyncSession) -> Facility:
    """
    Fetch facility details by facility ID.
    
    Args:
        facility_id: The facility identifier
        db: Database session
        
    Returns:
        Facility object
        
    Raises:
        FacilityNotFound: If facility is not found
    """
    query = select(Facility).where(Facility.facility_id == facility_id)
    result = await db.execute(query)
    facility = result.scalar_one_or_none()
    
    if facility is None:
        logger.warning(f"Facility not found: {facility_id}")
        raise FacilityNotFound(f"Facility {facility_id} not found")
    
    logger.info(f"Facility fetched: {facility_id}")
    return facility


async def get_facilities_by_account(account_id: str, db: AsyncSession) -> list:
    """
    Fetch all facilities associated with an account.
    
    Args:
        account_id: The account identifier
        db: Database session
        
    Returns:
        List of facility dictionaries
    """
    query = select(Facility).where(Facility.account_id == account_id)
    result = await db.execute(query)
    facilities = result.scalars().all()
    
    return [
        {
            "facility_id": facility.facility_id,
            "name": facility.name,
            "status": facility.status,
            "medical_license": facility.medical_license,
            "license_status": facility.license_status,
            "account_id": facility.account_id
        }
        for facility in facilities
    ]


async def search_facilities_by_name(name: str, db: AsyncSession) -> list:
    """
    Search facilities by name (case-insensitive partial match).
    
    Args:
        name: The name to search for
        db: Database session
        
    Returns:
        List of matching facility dictionaries
    """
    query = select(Facility).where(Facility.name.ilike(f"%{name}%"))
    result = await db.execute(query)
    facilities = result.scalars().all()
    
    return [
        {
            "facility_id": facility.facility_id,
            "name": facility.name,
            "status": facility.status,
            "medical_license": facility.medical_license,
            "license_status": facility.license_status,
            "account_id": facility.account_id
        }
        for facility in facilities
    ]

