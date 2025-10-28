# Quick Start Guide

This guide will help you get the conversational agent backend up and running quickly.

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## Step 1: Clone and Setup

```bash
cd "Agengt Usecase"
cp env.example .env
```

## Step 2: Configure Environment

Edit the `.env` file and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Step 3: Start Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis (optional)
- FastAPI application

## Step 4: Seed Database (Optional)

Wait for services to be ready (about 30 seconds), then:

```bash
docker-compose exec app python scripts/seed_data.py
```

## Step 5: Test the API

### Health Check
```bash
curl http://localhost:8000/health
```

### Send a Chat Message
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the status of Diamond Facility?",
    "session_id": "test123",
    "user_id": "user123"
  }'
```

### View API Documentation
Open in browser: http://localhost:8000/docs

## Example Use Cases

### 1. Ask about an Account
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me about account ACC001",
    "session_id": "session1",
    "user_id": "user1"
  }'
```

### 2. Ask about a Facility
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the status of Diamond Facility?",
    "session_id": "session1",
    "user_id": "user1"
  }'
```

### 3. Save a Note
```bash
curl -X POST http://localhost:8000/api/v1/notes \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "content": "Meeting notes about Diamond Facility",
    "account_id": "ACC001",
    "facility_id": "FAC001"
  }'
```

### 4. Fetch Your Notes
```bash
curl http://localhost:8000/api/v1/notes?user_id=user1&limit=10
```

### 5. Get Account Details Directly
```bash
curl http://localhost:8000/api/v1/account/ACC001
```

### 6. Search Facilities
```bash
curl "http://localhost:8000/api/v1/facilities/search?name=Diamond"
```

## Multi-Turn Conversation Example

```bash
# First message
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is Diamond Facility?",
    "session_id": "session1",
    "user_id": "user1"
  }'

# Follow-up (uses context)
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Is its license renewed?",
    "session_id": "session1",
    "user_id": "user1"
  }'
```

## Viewing Logs

```bash
# View application logs
docker-compose logs -f app

# View database logs
docker-compose logs -f postgres
```

## Stopping Services

```bash
docker-compose down
```

## Troubleshooting

### Port Already in Use
If port 8000 is already in use, edit `docker-compose.yml` and change:
```yaml
ports:
  - "8080:8000"  # Use port 8080 instead
```

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker ps

# Test PostgreSQL connection
docker-compose exec postgres psql -U postgres -d agent_db -c "SELECT version();"
```

### Agent Not Responding
- Verify OPENAI_API_KEY is set correctly
- Check logs: `docker-compose logs app | grep -i error`
- Ensure you have sufficient OpenAI credits

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API documentation at http://localhost:8000/docs
- Check out the test suite: `pytest tests/ -v`
- Review the code structure in the project directories

## Development Mode

For local development without Docker:

```bash
# Install dependencies
pip install -r requirements.txt

# Set up PostgreSQL locally
# Update DATABASE_URL in .env

# Run the application
uvicorn app:app --reload
```

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_services.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

Enjoy building with the conversational agent backend!

