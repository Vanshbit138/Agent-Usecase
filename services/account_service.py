"""
Account service for business logic.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models.account import Account
from core.exceptions import AccountNotFound
import logging

logger = logging.getLogger(__name__)


async def get_account_by_id(account_id: str, db: AsyncSession) -> Account:
    """
    Fetch account details by account ID.
    
    Args:
        account_id: The account identifier
        db: Database session
        
    Returns:
        Account object
        
    Raises:
        AccountNotFound: If account is not found
    """
    query = select(Account).where(Account.account_id == account_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if account is None:
        logger.warning(f"Account not found: {account_id}")
        raise AccountNotFound(f"Account {account_id} not found")
    
    logger.info(f"Account fetched: {account_id}")
    return account


async def get_account_with_facilities(account_id: str, db: AsyncSession) -> dict:
    """
    Fetch account with associated facilities.
    
    Args:
        account_id: The account identifier
        db: Database session
        
    Returns:
        Dictionary with account details and facilities
    """
    # Query with eager loading of facilities
    query = select(Account).options(selectinload(Account.facilities)).where(Account.account_id == account_id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    
    if account is None:
        logger.warning(f"Account not found: {account_id}")
        raise AccountNotFound(f"Account {account_id} not found")
    
    # Access facilities relationship
    facilities_data = []
    for facility in account.facilities:
        facilities_data.append({
            "facility_id": facility.facility_id,
            "name": facility.name,
            "status": facility.status,
            "medical_license": facility.medical_license,
            "license_status": facility.license_status
        })
    
    return {
        "account_id": account.account_id,
        "name": account.name,
        "status": account.status,
        "tier": account.tier,
        "facilities": facilities_data
    }


async def get_all_accounts(db: AsyncSession, limit: int = 100) -> list:
    """
    Fetch all accounts.
    
    Args:
        db: Database session
        limit: Maximum number of accounts to return
        
    Returns:
        List of account dictionaries
    """
    query = select(Account).limit(limit)
    result = await db.execute(query)
    accounts = result.scalars().all()
    
    return [
        {
            "account_id": account.account_id,
            "name": account.name,
            "status": account.status,
            "tier": account.tier
        }
        for account in accounts
    ]

