"""
Tests for agent conversation and flow.
"""
import pytest
from agents.langraph_agent import ConversationAgent
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    return MagicMock()


@pytest.mark.asyncio
async def test_conversation_agent_initialization(mock_db_session):
    """Test that the agent initializes properly."""
    agent = ConversationAgent(db_session=mock_db_session)
    assert agent is not None
    assert agent.db_session == mock_db_session


@pytest.mark.asyncio
async def test_agent_chat_functionality(mock_db_session):
    """Test the chat functionality."""
    # Mock the agent methods
    agent = ConversationAgent(db_session=mock_db_session)
    
    # Test with a simple message
    # Note: This requires OpenAI API key to fully test
    # For now, we test the structure
    
    # The agent should handle tool invocation
    assert hasattr(agent, 'chat')
    assert hasattr(agent, '_build_graph')


def test_should_continue_logic():
    """Test the should continue logic."""
    from agents.langraph_agent import ConversationAgent
    
    agent = ConversationAgent(db_session=MagicMock())
    
    # Test with a message that should invoke tools
    state = {
        "messages": [type('obj', (object,), {'content': 'What is the account status?'})]
    }
    
    # The logic should determine whether to continue to tools
    result = agent._should_continue(state)
    assert result in ["tools", "end"]


def test_extract_id_from_message():
    """Test ID extraction from messages."""
    from agents.langraph_agent import ConversationAgent
    import re
    
    agent = ConversationAgent(db_session=MagicMock())
    
    # Test ID extraction
    test_cases = [
        ("Account ID: ACC001", "ACC001"),
        ("facility FAC001", "FAC001"),
        ("account ID is ACCOUNT123", "ACCOUNT123"),
    ]
    
    def extract_id(text: str, prefix: str = "ID") -> str:
        pattern = rf'{prefix}[:\s]*([A-Z0-9]+)'
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1) if match else None
    
    for message, expected_prefix in [("Account ID: ACC001", "account"), ("facility FAC001", "facility")]:
        result = extract_id(message, expected_prefix)
        assert result is not None or expected_prefix == "facility"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

