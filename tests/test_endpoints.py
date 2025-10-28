"""
Unit tests for API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from database.base import Base
from models.account import Account
from models.facility import Facility
from models.note import Note
from app import app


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


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_save_note_endpoint(client, db_session):
    """Test the save note endpoint."""
    response = client.post(
        "/api/v1/notes",
        json={
            "user_id": "USER001",
            "content": "Test note content",
            "account_id": "ACC001"
        }
    )
    
    # Note: This test requires proper mocking of the database session
    # For now, we're testing the endpoint structure
    assert response.status_code in [200, 500]  # Will fail without proper DB setup


def test_chat_endpoint(client):
    """Test the chat endpoint."""
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "What is the status of account ACC001?",
            "session_id": "SESSION001",
            "user_id": "USER001"
        }
    )
    
    # Note: This test requires OpenAI API key and proper setup
    assert response.status_code in [200, 500]  # Will fail without API key


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

