# Conversational Agent Backend

A production-grade backend system for a conversational agent-based application that manages accounts, facilities, and notes. Built with FastAPI, PostgreSQL, and Langraph.

## Features

- **Multi-turn Conversations**: Langraph-powered agent handles complex conversation flows
- **Account Management**: Fetch account details and associated facilities
- **Facility Management**: Search and retrieve facility information
- **Note Management**: Save, fetch, and filter user notes
- **Tool Invocation**: Agent can invoke tools to fetch data or perform actions
- **Scalable Architecture**: Clean separation of concerns with service layer, database layer, and API layer
- **Production Ready**: Docker containerization, logging, error handling, and testing

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Relational database for persistent storage
- **SQLAlchemy**: SQL toolkit and ORM
- **Langraph**: State management for conversational agents
- **LangChain**: LLM integration and tool calling
- **Redis** (Optional): Session state management
- **Docker**: Containerization

## Project Structure

```
.
├── app.py                 # FastAPI entry point
├── core/
│   ├── config.py          # Configuration management
│   ├── logging.py         # Logging configuration
│   └── exceptions.py      # Custom error handling
├── models/
│   ├── account.py         # Account model and schemas
│   ├── facility.py        # Facility model and schemas
│   └── note.py            # Note model and schemas
├── services/
│   ├── account_service.py # Account business logic
│   ├── facility_service.py# Facility business logic
│   └── note_service.py   # Note business logic
├── agents/
│   └── langraph_agent.py # Langraph agent integration
├── api/
│   └── routes.py         # API endpoints
├── database/
│   ├── base.py           # Base database configuration
│   └── postgres.py       # PostgreSQL connection management
├── tests/
│   ├── test_services.py  # Service layer tests
│   ├── test_endpoints.py# API endpoint tests
│   └── test_agent.py    # Agent tests
├── Dockerfile            # Container configuration
├── docker-compose.yml   # Multi-container orchestration
└── requirements.txt     # Python dependencies
```

## Database Schema

### Accounts Table
- `account_id` (PK): Unique account identifier
- `name`: Account name
- `status`: Account status (e.g., ACTIVE, INACTIVE)
- `tier`: Account tier level
- `created_at`, `updated_at`: Timestamps

### Facilities Table
- `facility_id` (PK): Unique facility identifier
- `account_id` (FK): Reference to accounts table
- `name`: Facility name
- `status`: Facility status
- `medical_license`: Medical license number
- `license_status`: License status
- `created_at`, `updated_at`: Timestamps

### Notes Table
- `id` (PK): Auto-incrementing note identifier
- `user_id`: User identifier
- `account_id` (FK, optional): Reference to accounts table
- `facility_id` (FK, optional): Reference to facilities table
- `content`: Note content
- `created_at`, `updated_at`: Timestamps

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- OpenAI API key (for Langraph agent)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd "Agengt Usecase"
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Run with Docker Compose**
```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- Redis on port 6379
- FastAPI application on port 8000

4. **Seed the database (optional)**
```bash
python scripts/seed_data.py
```

### Local Development Setup

1. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up PostgreSQL**
```bash
# Start PostgreSQL (if using Docker)
docker run -d --name agent_postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=agent_db \
  -p 5432:5432 postgres:15
```

4. **Run the application**
```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Chat Endpoint
```http
POST /api/v1/chat
Content-Type: application/json

{
  "message": "What is the status of Diamond Facility?",
  "session_id": "session123",
  "user_id": "user123"
}
```

### Get Account Details
```http
GET /api/v1/account/{account_id}
```

### Get Facility Details
```http
GET /api/v1/facility/{facility_id}
```

### Search Facilities
```http
GET /api/v1/facilities/search?name=Diamond
```

### Save Note
```http
POST /api/v1/notes
Content-Type: application/json

{
  "user_id": "user123",
  "content": "Meeting notes about account",
  "account_id": "ACC001",
  "facility_id": "FAC001"
}
```

### Fetch Notes
```http
GET /api/v1/notes?user_id=user123&limit=10
```

### API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Example Conversation Flow

**User**: "What is the status of Diamond Facility?"

**Agent** (thinking):
1. Identifies intent: fetch_facility
2. Extracts facility name: "Diamond"
3. Invokes tool: search_facilities_by_name("Diamond")
4. Returns: "Diamond Facility is ACTIVE, Medical License G38840 is Renewed."

**User**: "Save a note about this facility"

**Agent** (thinking):
1. Identifies intent: save_note
2. Uses context from previous interaction (facility_id)
3. Saves note with facility reference
4. Returns: "Note saved successfully with ID: 123"

## Testing

### Run Tests
```bash
pytest tests/ -v
```

### Run Specific Test Files
```bash
pytest tests/test_services.py -v
pytest tests/test_endpoints.py -v
pytest tests/test_agent.py -v
```

### Test Coverage
```bash
pytest --cov=. --cov-report=html
```

## Docker Commands

### Build and Start
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f app
```

### Stop Services
```bash
docker-compose down
```

### Rebuild After Code Changes
```bash
docker-compose up --build
```

## Development

### Code Style
- Follow PEP 8 conventions
- Use type hints for all functions
- Add docstrings for all classes and functions
- Use Google-style docstrings

### Adding New Features
1. Create database model in `models/`
2. Add service functions in `services/`
3. Create API routes in `api/routes.py`
4. Add agent tools in `agents/langraph_agent.py`
5. Write tests in `tests/`

### Logging
Logs are written to `logs/app.log` and stdout. Log levels:
- DEBUG: Detailed information
- INFO: General information
- WARNING: Warning messages
- ERROR: Error messages
- CRITICAL: Critical errors

## Deployment

### Production Considerations
1. Set `DEBUG=False` in environment
2. Use strong database credentials
3. Configure CORS for specific origins
4. Set up SSL/TLS
5. Configure reverse proxy (nginx)
6. Set up monitoring (Prometheus, Grafana)
7. Implement rate limiting
8. Configure backup strategy

### Environment Variables
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0
REDIS_ENABLED=true
OPENAI_API_KEY=sk-...
LOG_LEVEL=INFO
CORS_ORIGINS=["https://yourdomain.com"]
```

## Troubleshooting

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker ps

# View PostgreSQL logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U postgres -d agent_db
```

### Agent Not Responding
- Check OpenAI API key is set
- Verify API key is valid
- Check logs for errors

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

## License

MIT License

## Support

For issues and questions, please open an issue on the repository.

