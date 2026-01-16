# Setup Guide

Detailed setup instructions for the Personal AI Assistant.

## Prerequisites

- **Python 3.11+**: Download from [python.org](https://www.python.org/downloads/)
- **Node.js 18+** (optional): Download from [nodejs.org](https://nodejs.org/)
- **Git**: For version control
- **API Keys**: See "Obtaining API Keys" section below

## Step 1: Clone or Download the Project

```bash
# Clone the repository
git clone https://github.com/your-repo/ai-assistant.git
cd ai-assistant

# Or download as ZIP and extract
unzip ai-assistant-main.zip
cd ai-assistant-main
```

## Step 2: Obtain API Keys

### OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to "API keys" → "Create new secret key"
4. Copy the key (save securely)

### Anthropic (Claude) API Key

1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Go to "API Keys"
4. Create new API key
5. Copy the key

### Google OAuth Setup (Gmail & Calendar)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "AI Assistant"
3. Enable APIs:
   - Gmail API
   - Google Calendar API
4. Create OAuth 2.0 Desktop App:
   - Go to "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app"
   - Download credentials as JSON
   - Rename to `credentials.json` and place in `/backend` directory

### Twilio Setup (WhatsApp)

1. Sign up at [Twilio](https://www.twilio.com/)
2. Verify phone number
3. Get WhatsApp Sandbox number from:
   - Console → Messaging → Try it out → WhatsApp
4. Copy:
   - Account SID
   - Auth Token
   - Phone Number (format: `+1234567890`)

### LinkedIn API

1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/)
2. Create application
3. Request access to API
4. Generate access token
5. Copy token

## Step 3: Configure Environment Variables

1. Create `.env` file in project root:

```bash
cp .env.example .env
```

2. Edit `.env` with your API keys:

```env
# API Keys
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Google Services
GMAIL_CLIENT_ID=your-client-id.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=your-client-secret
CALENDAR_CLIENT_ID=your-client-id.apps.googleusercontent.com
CALENDAR_CLIENT_SECRET=your-client-secret

# LinkedIn
LINKEDIN_ACCESS_TOKEN=your-access-token

# Twilio
TWILIO_ACCOUNT_SID=ACyour-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# Application Config
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
FRONTEND_URL=http://localhost:3000
API_BASE_URL=http://localhost:8000
```

3. **Important**: Never commit `.env` file to git

## Step 4: Install Backend Dependencies

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list
```

## Step 5: Configure Google OAuth (First Time)

```bash
# From backend directory
# When you run the server for the first time, it will prompt you to authorize
# This creates token.pickle and calendar_token.pickle files

python -m uvicorn server:app --reload
```

The first request to Gmail or Calendar will:
1. Open a browser window
2. Ask to authorize the application
3. Create token files for future use

## Step 6: Start Backend Server

```bash
# From backend directory with venv activated
python -m uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

## Step 7: Start Frontend Server

Open a new terminal:

```bash
# Option 1: Python (simplest)
cd frontend
python -m http.server 3000

# Option 2: Node.js http-server
cd frontend
npx http-server -p 3000

# Option 3: Node.js live-server (hot reload)
npm install -g live-server
live-server frontend --port=3000
```

Expected output:
```
Serving HTTP on 0.0.0.0 port 3000
```

## Step 8: Access the Application

Open your browser and navigate to:

```
http://localhost:3000
```

You should see the AI Assistant Dashboard.

## Testing the Setup

### 1. Test Backend Health

```bash
# In another terminal
curl http://localhost:8000/

# Expected response:
# {"status":"healthy","version":"1.0.0"}
```

### 2. Test API Endpoints

```bash
# Get emails
curl http://localhost:8000/api/emails

# Get calendar
curl http://localhost:8000/api/calendar

# Summarize
curl -X POST http://localhost:8000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{"include_emails":true,"include_calendar":true}'
```

### 3. Run Test Suite

```bash
# From project root
pytest tests/ -v
```

## Docker Setup (Alternative)

If you prefer Docker:

```bash
# Build and start
docker-compose up --build

# Services available at:
# - Frontend: http://localhost:3000
# - Backend: http://localhost:8000
# - Redis: localhost:6379

# Stop services
docker-compose down
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'fastapi'"

**Solution:**
```bash
# Activate venv if not already activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows

# Reinstall requirements
pip install -r requirements.txt
```

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Change port in .env
API_PORT=8001

# Start server on new port
python -m uvicorn server:app --port 8001
```

### Issue: "Gmail authentication failed"

**Solution:**
1. Ensure `credentials.json` exists in backend directory
2. Delete `token.pickle` to force re-authentication
3. First request will open OAuth dialog in browser
4. Grant permissions

### Issue: "OpenAI API key not found"

**Solution:**
```bash
# Check .env file has key
grep OPENAI_API_KEY .env

# If empty, add:
OPENAI_API_KEY=sk-your-actual-key

# Test API key
python -c "import openai; print('OK' if openai.api_key else 'NOT SET')"
```

### Issue: Frontend shows "Cannot reach API"

**Solution:**
1. Ensure backend server is running on port 8000
2. Check `API_BASE_URL` in frontend/script.js matches backend URL
3. Check browser console for CORS errors
4. Verify CORS middleware is enabled in backend

### Issue: CORS errors in browser console

**Solution:**
1. Backend has CORS enabled by default
2. If issues persist, check frontend URL matches `FRONTEND_URL` in .env
3. Clear browser cache and refresh

## Development Workflow

### Daily Development

1. Terminal 1: Start backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m uvicorn server:app --reload
```

2. Terminal 2: Start frontend
```bash
cd frontend
python -m http.server 3000
```

3. Terminal 3: Run tests
```bash
pytest tests/ -v --watch
```

### Adding New Dependencies

```bash
# Backend
cd backend
pip install new-package
pip freeze > requirements.txt

# Frontend (if using npm)
npm install new-package
```

## Production Checklist

- [ ] Set `DEBUG=False` in .env
- [ ] Add authentication tokens
- [ ] Configure HTTPS certificates
- [ ] Set up database (PostgreSQL recommended)
- [ ] Configure logging service
- [ ] Set up monitoring/alerting
- [ ] Configure rate limiting
- [ ] Add input validation
- [ ] Security audit
- [ ] Performance testing
- [ ] Load testing
- [ ] Backup strategy

## Next Steps

1. Read [API.md](API.md) for API documentation
2. Read [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
3. Customize dashboard styling in frontend/styles.css
4. Add more integrations in backend/integrations/
5. Configure monitoring and logging
6. Set up CI/CD pipeline

## Support & Resources

- **Issues**: Open GitHub issue
- **Documentation**: Check `/docs` folder
- **API Reference**: See [API.md](API.md)
- **Examples**: See `curl` and JavaScript examples in [API.md](API.md)
- **Stack Overflow**: Tag with `fastapi`, `openai`, `google-calendar`

## Quick Reference

| Task | Command |
|------|---------|
| Start backend | `uvicorn server:app --reload` |
| Start frontend | `python -m http.server 3000` |
| Run tests | `pytest tests/ -v` |
| View API docs | `http://localhost:8000/docs` |
| Check health | `curl http://localhost:8000/` |
| Docker start | `docker-compose up` |
| Docker stop | `docker-compose down` |
| Activate venv | `source venv/bin/activate` |
| Deactivate venv | `deactivate` |

---

Questions? Check [FAQ.md](FAQ.md) or open an issue!
