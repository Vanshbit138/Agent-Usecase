"""
Unit tests for service layer.
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from core.exceptions import AccountNotFound, FacilityNotFound
from services.account_service import get_account_by_id
from services.facility_service import get_facility_by_id
from services.note_service import save_note, get_notes_by_user
from models.account import Account
from models.facility import Facility
from models.note import Note
from database.base import Base


@pytest.fixture
async def db_session():
    """Create a test database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    
    async with async_session() as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def sample_account(db_session):
    """Create a sample account for testing."""
    account = Account(
        account_id="ACC001",
        name="Test Account",
        status="ACTIVE",
        tier="PREMIUM"
    )
    db_session.add(account)
    await db_session.commit()
    return account


@pytest.fixture
async def sample_facility(db_session, sample_account):
    """Create a sample facility for testing."""
    facility = Facility(
        facility_id="FAC001",
        account_id="ACC001",
        name="Test Facility",
        status="ACTIVE",
        medical_license="LIC123",
        license_status="RENEWED"
    )
    db_session.add(facility)
    await db_session.commit()
    return facility


@pytest.mark.asyncio
async def test_get_account_by_id_success(db_session, sample_account):
    """Test fetching an account by ID."""
    account = await get_account_by_id("ACC001", db_session)
    assert account.account_id == "ACC001"
    assert account.name == "Test Account"
    assert account.status == "ACTIVE"


@pytest.mark.asyncio
async def test_get_account_by_id_not_found(db_session):
    """Test fetching a non-existent account."""
    with pytest.raises(AccountNotFound):
        await get_account_by_id("NONEXISTENT", db_session)


@pytest.mark.asyncio
async def test_get_facility_by_id_success(db_session, sample_facility):
    """Test fetching a facility by ID."""
    facility = await get_facility_by_id("FAC001", db_session)
    assert facility.facility_id == "FAC001"
    assert facility.name == "Test Facility"
    assert facility.status == "ACTIVE"


@pytest.mark.asyncio
async def test_get_facility_by_id_not_found(db_session):
    """Test fetching a non-existent facility."""
    with pytest.raises(FacilityNotFound):
        await get_facility_by_id("NONEXISTENT", db_session)


@pytest.mark.asyncio
async def test_save_note(db_session):
    """Test saving a note."""
    note = await save_note(
        user_id="USER001",
        content="Test note content",
        db=db_session,
        account_id="ACC001"
    )
    assert note.id is not None
    assert note.user_id == "USER001"
    assert note.content == "Test note content"
    assert note.account_id == "ACC001"


@pytest.mark.asyncio
async def test_get_notes_by_user(db_session):
    """Test fetching notes for a user."""
    # Save multiple notes
    await save_note("USER001", "Note 1", db_session)
    await save_note("USER001", "Note 2", db_session)
    await save_note("USER002", "Note 3", db_session)
    
    # Fetch notes for USER001
    notes = await get_notes_by_user("USER001", db_session)
    assert len(notes) == 2
    assert all(note["user_id"] == "USER001" for note in notes)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

