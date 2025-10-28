# API Examples

This document provides comprehensive examples for using the Conversational Agent API.

## Base URL
```
http://localhost:8000
```

## Authentication
Currently, no authentication is required. Add JWT tokens or API keys in production.

---

## 1. Health Check

**Endpoint:** `GET /health`

**cURL:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "app": "Agent Backend API"
}
```

---

## 2. Chat with Agent

**Endpoint:** `POST /api/v1/chat`

**cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the status of Diamond Facility?",
    "session_id": "session_123",
    "user_id": "user_123"
  }'
```

**Request Body:**
```json
{
  "message": "string",
  "session_id": "string",
  "user_id": "string"
}
```

**Response:**
```json
{
  "response": "Diamond Facility is ACTIVE, Medical License G38840 is Renewed.",
  "session_id": "session_123"
}
```

---

## 3. Get Account Details

**Endpoint:** `GET /api/v1/account/{account_id}`

**cURL:**
```bash
curl http://localhost:8000/api/v1/account/ACC001
```

**Response:**
```json
{
  "account_id": "ACC001",
  "name": "Diamond Healthcare",
  "status": "ACTIVE",
  "tier": "PREMIUM",
  "facilities": [
    {
      "facility_id": "FAC001",
      "name": "Diamond Facility",
      "status": "ACTIVE",
      "medical_license": "G38840",
      "license_status": "RENEWED"
    }
  ]
}
```

---

## 4. Get Facility Details

**Endpoint:** `GET /api/v1/facility/{facility_id}`

**cURL:**
```bash
curl http://localhost:8000/api/v1/facility/FAC001
```

**Response:**
```json
{
  "facility_id": "FAC001",
  "name": "Diamond Facility",
  "status": "ACTIVE",
  "medical_license": "G38840",
  "license_status": "RENEWED",
  "account_id": "ACC001"
}
```

---

## 5. Search Facilities

**Endpoint:** `GET /api/v1/facilities/search`

**cURL:**
```bash
curl "http://localhost:8000/api/v1/facilities/search?name=Diamond"
```

**Query Parameters:**
- `name` (required): Facility name to search for

**Response:**
```json
{
  "facilities": [
    {
      "facility_id": "FAC001",
      "name": "Diamond Facility",
      "status": "ACTIVE",
      "medical_license": "G38840",
      "license_status": "RENEWED",
      "account_id": "ACC001"
    }
  ]
}
```

---

## 6. Save a Note

**Endpoint:** `POST /api/v1/notes`

**cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/notes \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "content": "Follow up with Diamond Facility about license renewal",
    "account_id": "ACC001",
    "facility_id": "FAC001"
  }'
```

**Request Body:**
```json
{
  "user_id": "string",
  "content": "string",
  "account_id": "string (optional)",
  "facility_id": "string (optional)"
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": "user_123",
  "content": "Follow up with Diamond Facility about license renewal",
  "account_id": "ACC001",
  "facility_id": "FAC001"
}
```

---

## 7. Fetch Notes

**Endpoint:** `GET /api/v1/notes`

**cURL:**
```bash
curl "http://localhost:8000/api/v1/notes?user_id=user_123&limit=10"
```

**Query Parameters:**
- `user_id` (optional): Filter by user ID
- `account_id` (optional): Filter by account ID
- `facility_id` (optional): Filter by facility ID
- `limit` (optional): Maximum number of notes to return (default: 10)

**Response:**
```json
{
  "notes": [
    {
      "id": 1,
      "user_id": "user_123",
      "content": "Follow up with Diamond Facility about license renewal",
      "account_id": "ACC001",
      "facility_id": "FAC001",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    }
  ],
  "count": 1
}
```

---

## 8. Get Specific Note

**Endpoint:** `GET /api/v1/notes/{note_id}`

**cURL:**
```bash
curl http://localhost:8000/api/v1/notes/1
```

**Response:**
```json
{
  "id": 1,
  "user_id": "user_123",
  "content": "Follow up with Diamond Facility about license renewal",
  "account_id": "ACC001",
  "facility_id": "FAC001"
}
```

---

## Conversation Examples

### Example 1: Multi-turn Conversation

**Turn 1: Ask about account**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me about account ACC001",
    "session_id": "conversation_1",
    "user_id": "user_123"
  }'
```

**Response:**
```json
{
  "response": "Account ACC001 (Diamond Healthcare) is ACTIVE with PREMIUM tier. It has 2 facilities.",
  "session_id": "conversation_1"
}
```

**Turn 2: Ask about facilities**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are those facilities?",
    "session_id": "conversation_1",
    "user_id": "user_123"
  }'
```

**Response:**
```json
{
  "response": "The facilities are: Diamond Facility (ACTIVE, License: G38840 - RENEWED) and Diamond Outpatient Center (ACTIVE, License: G38841 - RENEWED).",
  "session_id": "conversation_1"
}
```

**Turn 3: Save a note**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Save a note: Follow up on Diamond Facility licensing",
    "session_id": "conversation_1",
    "user_id": "user_123"
  }'
```

**Response:**
```json
{
  "response": "Note saved successfully with ID: 2",
  "session_id": "conversation_1"
}
```

---

## Python Examples

### Using requests library

```python
import requests

BASE_URL = "http://localhost:8000"

# Chat with agent
def chat(message: str, session_id: str, user_id: str):
    response = requests.post(
        f"{BASE_URL}/api/v1/chat",
        json={
            "message": message,
            "session_id": session_id,
            "user_id": user_id
        }
    )
    return response.json()

# Save a note
def save_note(user_id: str, content: str, account_id: str = None):
    response = requests.post(
        f"{BASE_URL}/api/v1/notes",
        json={
            "user_id": user_id,
            "content": content,
            "account_id": account_id
        }
    )
    return response.json()

# Get account
def get_account(account_id: str):
    response = requests.get(f"{BASE_URL}/api/v1/account/{account_id}")
    return response.json()

# Usage
account = get_account("ACC001")
chat_response = chat("What is Diamond Facility?", "session1", "user1")
```

---

## JavaScript/Node.js Examples

```javascript
const axios = require('axios');

const BASE_URL = 'http://localhost:8000';

// Chat with agent
async function chat(message, sessionId, userId) {
  const response = await axios.post(`${BASE_URL}/api/v1/chat`, {
    message,
    session_id: sessionId,
    user_id: userId
  });
  return response.data;
}

// Save a note
async function saveNote(userId, content, accountId = null) {
  const response = await axios.post(`${BASE_URL}/api/v1/notes`, {
    user_id: userId,
    content,
    account_id: accountId
  });
  return response.data;
}

// Usage
async function example() {
  const result = await chat('What is Diamond Facility?', 'session1', 'user1');
  console.log(result.response);
}

example();
```

---

## Postman Collection

You can import this collection into Postman:

```json
{
  "info": {
    "name": "Agent API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "http://localhost:8000/health"
      }
    },
    {
      "name": "Chat",
      "request": {
        "method": "POST",
        "url": "http://localhost:8000/api/v1/chat",
        "body": {
          "mode": "json",
          "raw": "{\n  \"message\": \"What is Diamond Facility?\",\n  \"session_id\": \"session1\",\n  \"user_id\": \"user1\"\n}"
        }
      }
    },
    {
      "name": "Get Account",
      "request": {
        "method": "GET",
        "url": "http://localhost:8000/api/v1/account/ACC001"
      }
    }
  ]
}
```

---

## Error Responses

### 404 Not Found
```json
{
  "detail": "Account ACC999 not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Invalid request"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Database error"
}
```

---

## Interactive API Documentation

Visit these URLs for interactive documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

You can test endpoints directly from the browser!

