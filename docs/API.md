# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT token-based authentication.

## Response Format

All responses are in JSON format:

```json
{
  "status": "success",
  "data": {},
  "error": null
}
```

## Endpoints

### 1. Health Checks

#### GET /
Basic health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

**Status Code:** 200

---

#### GET /api/health
Detailed health check with service status

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "gmail": "connected",
    "calendar": "connected",
    "twilio": "connected",
    "linkedin": "connected",
    "ai": "ready"
  }
}
```

**Status Code:** 200

---

### 2. Summarization

#### POST /api/summarize
Generate AI-powered daily summary and priority tasks

**Request Body:**
```json
{
  "include_emails": true,
  "include_calendar": true,
  "include_linkedin": true,
  "include_messages": true,
  "ai_model": "openai"
}
```

**Query Parameters:**
- `include_emails` (boolean, optional): Include email data. Default: true
- `include_calendar` (boolean, optional): Include calendar events. Default: true
- `include_linkedin` (boolean, optional): Include LinkedIn updates. Default: true
- `include_messages` (boolean, optional): Include WhatsApp messages. Default: true
- `ai_model` (string, optional): AI model to use - "openai" or "claude". Default: "openai"

**Response:**
```json
{
  "daily_summary": "Today you have 5 unread emails, 3 calendar events, and 2 pending messages. Key priorities: Review quarterly review feedback, Attend 2pm client meeting, Reply to John's email.",
  "priority_tasks": [
    "Review quarterly review feedback",
    "Attend 2pm client meeting",
    "Reply to John's email",
    "Prepare presentation slides",
    "Follow up on project deadline"
  ],
  "email_count": 5,
  "upcoming_events": [
    "Team Standup",
    "Client Meeting",
    "1:1 with Manager"
  ],
  "messages_count": 2,
  "generated_at": "2024-01-16T10:30:45.123456"
}
```

**Status Code:** 200 (Success), 500 (Error)

---

### 3. Email Endpoints

#### GET /api/emails
Fetch unread emails

**Response:**
```json
{
  "status": "success",
  "count": 5,
  "emails": [
    {
      "id": "msg_12345",
      "from": "john@example.com",
      "subject": "Project Update",
      "date": "2024-01-16 09:45:00",
      "body": "Hi, here's the update on the project..."
    }
  ]
}
```

**Status Code:** 200 (Success), 500 (Error)

---

### 4. Calendar Endpoints

#### GET /api/calendar
Get today's calendar events

**Response:**
```json
{
  "status": "success",
  "count": 3,
  "events": [
    {
      "id": "event_123",
      "summary": "Team Standup",
      "start": "2024-01-16T09:00:00Z",
      "end": "2024-01-16T09:30:00Z",
      "location": "Conference Room A",
      "description": "Daily team sync",
      "attendees": 5
    }
  ]
}
```

**Status Code:** 200 (Success), 500 (Error)

---

### 5. Message Endpoints

#### GET /api/messages
Fetch WhatsApp messages

**Response:**
```json
{
  "status": "success",
  "count": 2,
  "messages": [
    {
      "from": "+1234567890",
      "body": "Hi! How's your day going?",
      "date": "2024-01-16 10:15:00"
    }
  ]
}
```

**Status Code:** 200 (Success), 500 (Error)

---

### 6. LinkedIn Endpoints

#### GET /api/linkedin
Get LinkedIn notifications and updates

**Response:**
```json
{
  "status": "success",
  "count": 3,
  "notifications": [
    {
      "id": "notif_1",
      "type": "connection_request",
      "message": "Connection requests pending",
      "count": 2
    },
    {
      "id": "notif_2",
      "type": "profile_views",
      "message": "Profile views this week",
      "count": 15
    }
  ]
}
```

**Status Code:** 200 (Success), 500 (Error)

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Codes

| Status Code | Description |
|------------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid parameters) |
| 401 | Unauthorized (authentication required) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

### Example Error Response

```json
{
  "detail": "Gmail API authentication failed. Please configure credentials.json"
}
```

---

## Rate Limiting

Currently not implemented. Recommended for production:
- 100 requests per minute per IP
- 1000 requests per hour per user

---

## CORS Headers

All endpoints include CORS headers for cross-origin requests:

```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

---

## Pagination

Not yet implemented. Planned for future releases:

```
GET /api/emails?page=1&limit=20
```

---

## Filtering

Planned features:

```
GET /api/emails?from=john@example.com&unread=true
GET /api/calendar?start_date=2024-01-16&end_date=2024-01-31
```

---

## Examples

### Using cURL

```bash
# Health check
curl http://localhost:8000/

# Get emails
curl http://localhost:8000/api/emails

# Summarize with OpenAI
curl -X POST http://localhost:8000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "include_emails": true,
    "include_calendar": true,
    "ai_model": "openai"
  }'

# Summarize with Claude
curl -X POST http://localhost:8000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "include_emails": true,
    "include_calendar": true,
    "ai_model": "claude"
  }'
```

### Using JavaScript/Fetch

```javascript
// Fetch summary
fetch('http://localhost:8000/api/summarize', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    include_emails: true,
    include_calendar: true,
    ai_model: 'openai'
  })
})
.then(res => res.json())
.then(data => console.log(data));

// Fetch emails
fetch('http://localhost:8000/api/emails')
  .then(res => res.json())
  .then(data => console.log(data));
```

### Using Python

```python
import requests

# Get summary
response = requests.post('http://localhost:8000/api/summarize', json={
    'include_emails': True,
    'include_calendar': True,
    'ai_model': 'openai'
})
print(response.json())

# Get emails
response = requests.get('http://localhost:8000/api/emails')
print(response.json())
```

---

## Versioning

Current API Version: **1.0.0**

Version will be included in future responses:
```json
{
  "api_version": "1.0.0",
  "data": {}
}
```

---

## Changelog

### v1.0.0 (Initial Release)
- Basic CRUD endpoints for emails, calendar, messages
- AI summarization with OpenAI and Claude
- Health check endpoints
- CORS support
- Error handling

---

## Support

For API issues:
1. Check [SETUP.md](SETUP.md) for configuration help
2. Review error logs in backend terminal
3. Ensure all environment variables are set in `.env`
4. Test individual endpoints using provided cURL examples
