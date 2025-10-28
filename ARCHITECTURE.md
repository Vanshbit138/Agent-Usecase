# Architecture Documentation

## System Overview

This is a production-grade backend system for a conversational agent application. It handles multi-turn conversations, manages accounts and facilities, and provides note-taking capabilities.

## Architecture Layers

### 1. API Layer (`api/routes.py`)
- FastAPI routes for handling HTTP requests
- Request/Response validation using Pydantic
- Error handling and logging
- Endpoints:
  - `/api/v1/chat` - Conversational agent endpoint
  - `/api/v1/notes` - Note management (CRUD)
  - `/api/v1/account/{id}` - Account details
  - `/api/v1/facility/{id}` - Facility details
  - `/api/v1/facilities/search` - Facility search

### 2. Agent Layer (`agents/langraph_agent.py`)
- Conversational agent powered by Langraph
- Tool invocation for data fetching
- Context management for multi-turn conversations
- Intent recognition and routing
- LLM integration via OpenAI

**Key Components:**
- `ConversationAgent`: Main agent class
- `AgentState`: Conversation state management
- Graph-based conversation flow:
  1. User sends message
  2. Agent processes intent
  3. Tools are invoked if needed
  4. Response is generated
  5. Context is updated

### 3. Service Layer (`services/`)
- Business logic for all operations
- Database interaction abstraction
- Error handling and logging

**Services:**
- `account_service.py`: Account operations
  - `get_account_by_id()`: Fetch account by ID
  - `get_account_with_facilities()`: Get account with facilities
  - `get_all_accounts()`: List all accounts

- `facility_service.py`: Facility operations
  - `get_facility_by_id()`: Fetch facility by ID
  - `get_facilities_by_account()`: Get facilities for an account
  - `search_facilities_by_name()`: Search facilities

- `note_service.py`: Note operations
  - `save_note()`: Create a new note
  - `get_note_by_id()`: Fetch note by ID
  - `get_notes_by_user()`: Get user's notes
  - `get_notes_with_filters()`: Advanced filtering
  - `update_note()`: Update note content
  - `delete_note()`: Delete a note

### 4. Database Layer (`database/`)
- SQLAlchemy ORM integration
- Async database operations
- Connection pooling
- Transaction management

**Components:**
- `base.py`: Base model class
- `postgres.py`: PostgreSQL connection and session management
  - `get_db()`: Dependency injection for database sessions
  - `init_db()`: Database initialization

### 5. Data Models (`models/`)
- Database schemas using SQLAlchemy
- Pydantic schemas for validation

**Models:**
- `Account`: Accounts table (id, name, status, tier, timestamps)
- `Facility`: Facilities table (id, name, status, license, account_id, timestamps)
- `Note`: Notes table (id, user_id, content, account_id, facility_id, timestamps)

**Relationships:**
- Account 1:N Facility
- Account/Facility 1:N Note

## Data Flow

### Conversation Flow

```
User Request
    ↓
FastAPI Route (/api/v1/chat)
    ↓
ConversationAgent.chat()
    ↓
Langraph State Graph
    ↓
Intent Recognition
    ↓
Tool Invocation (if needed)
    ↓
Service Layer (database operations)
    ↓
Response Generation
    ↓
Return to User
```

### Tool Invocation Flow

```
User: "What is Diamond Facility?"
    ↓
Agent identifies: fetch_facility tool
    ↓
Extracts: facility_name = "Diamond"
    ↓
Calls: search_facilities_by_name("Diamond")
    ↓
Service queries database
    ↓
Returns facility details
    ↓
Agent formats response
    ↓
Returns: "Diamond Facility is ACTIVE, Medical License G38840 is Renewed."
```

## Key Design Decisions

### 1. Async/Await Throughout
- All database operations are async
- Uses SQLAlchemy async engine
- Non-blocking I/O for better performance

### 2. Service Layer Pattern
- Separates business logic from API layer
- Makes testing easier
- Enables code reuse

### 3. Dependency Injection
- Database sessions injected via FastAPI dependencies
- Easy to mock for testing
- Cleaner code

### 4. Type Hints Everywhere
- Full type annotations for better IDE support
- Catches errors early
- Self-documenting code

### 5. Comprehensive Error Handling
- Custom exceptions for different error types
- HTTP exception mapping
- Detailed logging

### 6. State Management
- Context stored in agent state
- Tracks current account, facility
- Maintains conversation history

## Scalability Considerations

### 1. Database
- PostgreSQL connection pooling
- Indexes on frequently queried fields (user_id, account_id, facility_id)
- Async operations prevent blocking

### 2. Caching (Optional)
- Redis integration for session state
- Can cache frequently accessed data
- Configurable via environment variables

### 3. Load Balancing
- Stateless design allows horizontal scaling
- Docker containers can be replicated
- Use nginx/HAProxy for load distribution

### 4. Monitoring
- Logging configured at all levels
- Can integrate Prometheus metrics
- Health check endpoint available

## Security Considerations

### 1. Input Validation
- Pydantic models validate all inputs
- SQL injection prevented by SQLAlchemy ORM
- Type checking prevents data errors

### 2. Authentication (Future Enhancement)
- Can add JWT token validation
- User authentication middleware
- Session management

### 3. Environment Variables
- Sensitive data in .env file
- Never commit credentials
- Use secrets management in production

## Testing Strategy

### 1. Unit Tests
- Service layer tests with mocked database
- Test individual functions in isolation
- Fast execution

### 2. Integration Tests
- Test API endpoints
- Test database operations
- Test agent workflow

### 3. End-to-End Tests
- Test full conversation flows
- Test tool invocation
- Test multi-turn conversations

## Deployment

### Docker
- Multi-stage builds for smaller images
- Separate containers for app, database, redis
- Environment-based configuration

### Database Migrations (Future)
- Alembic for schema versioning
- Migration scripts for production upgrades

### CI/CD (Future)
- Automated testing on push
- Docker image building
- Deployment automation

## Extensibility

### Adding New Tools
1. Add tool function in agent service
2. Register in `_execute_tool()` method
3. Add keywords in `_should_continue()`
4. Test with sample conversations

### Adding New Entities
1. Create model in `models/`
2. Create service in `services/`
3. Create API routes in `api/routes.py`
4. Add agent tools if needed

### Adding New Agent Capabilities
1. Extend `ConversationAgent` class
2. Add new nodes to Langraph
3. Define new state transitions
4. Implement new tools

## Performance Optimization

### 1. Database
- Add indexes for foreign keys
- Use connection pooling
- Optimize queries with eager loading

### 2. Caching
- Cache frequently accessed accounts/facilities
- Use Redis for session state
- Implement cache invalidation

### 3. LLM Optimization
- Cache similar queries
- Use streaming for large responses
- Implement rate limiting

## Monitoring and Logging

### Logging Levels
- DEBUG: Detailed execution flow
- INFO: General operations
- WARNING: Potential issues
- ERROR: Errors that need attention
- CRITICAL: System failures

### Metrics to Track
- API response times
- Database query performance
- Agent response generation time
- Error rates
- Active sessions

## Conclusion

This architecture provides:
- ✅ Clean separation of concerns
- ✅ Scalable design
- ✅ Testable code
- ✅ Production-ready infrastructure
- ✅ Extensible framework
- ✅ Comprehensive documentation

The system is designed to handle growth and can be extended with additional features as needed.

