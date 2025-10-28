"""
Script to seed the database with sample data.
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.postgres import AsyncSessionLocal
from models.account import Account
from models.facility import Facility
from models.note import Note
from datetime import datetime


async def seed_data():
    """Seed the database with sample data."""
    async with AsyncSessionLocal() as session:
        try:
            # Create sample accounts
            accounts = [
                Account(
                    account_id="ACC001",
                    name="Diamond Healthcare",
                    status="ACTIVE",
                    tier="PREMIUM"
                ),
                Account(
                    account_id="ACC002",
                    name="Golden Medical Group",
                    status="ACTIVE",
                    tier="STANDARD"
                ),
                Account(
                    account_id="ACC003",
                    name="Silver Wellness Center",
                    status="INACTIVE",
                    tier="BASIC"
                ),
            ]
            
            for account in accounts:
                session.add(account)
            
            # Create sample facilities
            facilities = [
                Facility(
                    facility_id="FAC001",
                    account_id="ACC001",
                    name="Diamond Facility",
                    status="ACTIVE",
                    medical_license="G38840",
                    license_status="RENEWED"
                ),
                Facility(
                    facility_id="FAC002",
                    account_id="ACC001",
                    name="Diamond Outpatient Center",
                    status="ACTIVE",
                    medical_license="G38841",
                    license_status="RENEWED"
                ),
                Facility(
                    facility_id="FAC003",
                    account_id="ACC002",
                    name="Golden Hospital",
                    status="ACTIVE",
                    medical_license="G38842",
                    license_status="RENEWED"
                ),
                Facility(
                    facility_id="FAC004",
                    account_id="ACC003",
                    name="Silver Clinic",
                    status="INACTIVE",
                    medical_license="G38843",
                    license_status="EXPIRED"
                ),
            ]
            
            for facility in facilities:
                session.add(facility)
            
            # Create sample notes
            notes = [
                Note(
                    user_id="USER001",
                    content="Follow up with Diamond Facility about license renewal",
                    account_id="ACC001",
                    facility_id="FAC001"
                ),
                Note(
                    user_id="USER001",
                    content="Monthly check-in with Golden Medical Group",
                    account_id="ACC002",
                    facility_id=None
                ),
                Note(
                    user_id="USER002",
                    content="Meeting notes from Silver Wellness Center",
                    account_id="ACC003",
                    facility_id="FAC004"
                ),
            ]
            
            for note in notes:
                session.add(note)
            
            await session.commit()
            
            print("✅ Database seeded successfully!")
            print(f"   - Created {len(accounts)} accounts")
            print(f"   - Created {len(facilities)} facilities")
            print(f"   - Created {len(notes)} notes")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Error seeding database: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(seed_data())

