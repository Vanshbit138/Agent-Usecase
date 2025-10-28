# Conversational Agent Backend

A production-grade backend system for a conversational agent-based application that manages accounts, facilities, and notes. Built with FastAPI, PostgreSQL, and Langraph.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker and Docker Compose
- OpenAI API key

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd "Agengt Usecase"

# Set up environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start with Docker (Recommended)
docker compose up -d

# Or run locally
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

## 📚 Documentation

All detailed documentation is organized in the `/docs` directory:

- **[Setup Guide](docs/setup/QUICKSTART.md)** - Quick start and installation instructions
- **[Architecture](docs/architecture/ARCHITECTURE.md)** - System architecture and design
- **[API Reference](docs/api-reference/API_EXAMPLES.md)** - API usage examples and endpoints
- **[Testing](docs/testing/TEST_RESULTS.md)** - Test results and strategy
- **[Deployment](docs/deployment/)** - Deployment guides and status

## ✨ Features

- **Multi-turn Conversations**: Langraph-powered agent handles complex conversation flows
- **Account Management**: Fetch account details and associated facilities
- **Facility Management**: Search and retrieve facility information with license tracking
- **Note Management**: Save, fetch, and filter user notes
- **Tool Invocation**: Agent can invoke tools to fetch data or perform actions
- **Scalable Architecture**: Clean separation of concerns
- **Production Ready**: Docker, logging, error handling, and testing

## 🛠️ Tech Stack

- **FastAPI**: Modern, fast web framework
- **PostgreSQL**: Relational database
- **SQLAlchemy**: SQL toolkit and ORM
- **Langraph**: State management for conversational agents
- **LangChain**: LLM integration and tool calling
- **Docker**: Containerization

## 📁 Project Structure

```
.
├── app.py                 # FastAPI entry point
├── core/                  # Core functionality
│   ├── config.py         # Configuration
│   ├── logging.py        # Logging setup
│   └── exceptions.py     # Error handling
├── models/               # Database models
│   ├── account.py
│   ├── facility.py
│   └── note.py
├── services/             # Business logic
│   ├── account_service.py
│   ├── facility_service.py
│   └── note_service.py
├── agents/               # AI agent
│   └── langraph_agent.py
├── api/                  # API routes
│   └── routes.py
├── database/             # Database layer
│   ├── base.py
│   └── postgres.py
├── tests/                # Test suite
│   ├── test_services.py
│   ├── test_endpoints.py
│   └── test_agent.py
├── scripts/              # Utility scripts
│   └── seed_data.py
├── docs/                 # Documentation
│   ├── setup/
│   ├── architecture/
│   ├── testing/
│   └── deployment/
├── Dockerfile            # Container config
├── docker-compose.yml    # Orchestration
├── pytest.ini            # Test configuration
├── pyproject.toml        # Project metadata
├── .pre-commit-config.yaml # Code quality hooks
└── requirements.txt      # Dependencies
```

## 🔗 API Endpoints

### Chat with Agent
```http
POST /api/v1/chat
Content-Type: application/json

{
  "message": "What is the status of Diamond Facility?",
  "session_id": "session1",
  "user_id": "user1"
}
```

### Get Account
```http
GET /api/v1/account/{account_id}
```

### Search Facilities
```http
GET /api/v1/facilities/search?name=Diamond
```

### Manage Notes
```http
POST /api/v1/notes    # Save a note
GET /api/v1/notes     # Fetch notes
```

### API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_services.py -v
```

## 📦 Development

### Pre-commit Hooks
```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run manually
pre-commit run --all-files
```

### Code Formatting
```bash
# Format with black
black .

# Sort imports with isort
isort .

# Lint with flake8
flake8 .
```

## 🐳 Docker Commands

```bash
# Start services
docker compose up -d

# View logs
docker compose logs -f app

# Stop services
docker compose down

# Seed database
docker compose exec app python scripts/seed_data.py
```

## 🔧 Configuration

Environment variables (`.env`):
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/agent_db
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=your_key_here
LOG_LEVEL=INFO
```

## 📊 Database Schema

### Accounts
- account_id (PK)
- name, status, tier
- created_at, updated_at

### Facilities
- facility_id (PK)
- account_id (FK)
- name, status, medical_license, license_status
- created_at, updated_at

### Notes
- id (PK)
- user_id, content
- account_id (FK), facility_id (FK)
- created_at, updated_at

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and pre-commit hooks
5. Submit a pull request

## 📝 License

MIT License

## 📞 Support

For issues and questions, please open an issue on the repository.

---

**Version:** 1.0.0  
**Last Updated:** October 28, 2025
