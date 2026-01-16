# Personal AI Assistant App

A full-stack AI-powered personal assistant that summarizes your daily emails, calendar events, LinkedIn updates, and messages using OpenAI or Claude AI.

## Features

- 📧 **Gmail Integration** - Fetch and summarize unread emails
- 📅 **Google Calendar** - Retrieve and display today's events
- 💼 **LinkedIn Integration** - Get professional network updates
- 💬 **WhatsApp/Twilio** - Retrieve incoming messages
- 🤖 **AI Summarization** - OpenAI GPT-3.5 or Claude 3 Haiku
- 🎨 **Modern Dashboard** - Tailwind CSS responsive UI
- 🔄 **REST API** - FastAPI backend with comprehensive endpoints
- 🐳 **Docker Support** - Easy containerized deployment
- 🧪 **Testing** - Pytest test suite included
- ⚡ **Production Ready** - Environment config, logging, error handling

## Architecture

```
├── backend/                    # FastAPI server
│   ├── server.py              # Main application
│   ├── requirements.txt        # Python dependencies
│   ├── integrations/           # External API integrations
│   │   ├── gmail_api.py
│   │   ├── calendar_api.py
│   │   ├── linkedin_api.py
│   │   ├── twilio_integration.py
│   │   └── ai_summarizer.py
│   └── __init__.py
├── frontend/                   # HTML/JS Dashboard
│   ├── index.html             # Main UI
│   ├── styles.css             # Tailwind CSS styling
│   └── script.js              # Frontend logic
├── tests/                      # Test suite
│   ├── test_backend.py        # API endpoint tests
│   └── __init__.py
├── docs/                       # Documentation
│   ├── API.md                 # API documentation
│   ├── SETUP.md               # Detailed setup guide
│   └── DEPLOYMENT.md          # Deployment instructions
├── .env.example               # Environment variables template
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Multi-container setup
└── README.md                  # This file
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ (optional, for frontend serving)
- Docker & Docker Compose (optional)
- API Keys:
  - OpenAI API Key ([get here](https://platform.openai.com/api-keys))
  - Anthropic API Key ([get here](https://console.anthropic.com/))
  - Google OAuth credentials (Gmail & Calendar)
  - Twilio Account (WhatsApp)
  - LinkedIn Access Token

### Setup

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd ai-assistant
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

4. **Start the backend server**
   ```bash
   cd backend
   python -m uvicorn server:app --reload
   ```
   Server runs at `http://localhost:8000`

5. **Start the frontend**
   ```bash
   # Option 1: Using Python's built-in server
   cd frontend
   python -m http.server 3000

   # Option 2: Using Node.js http-server
   npx http-server frontend -p 3000
   ```
   Dashboard at `http://localhost:3000`

## Docker Setup

### Run with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Services will be available at:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:3000
# - Redis: localhost:6379
```

### Run individual services

```bash
# Build Docker image
docker build -t ai-assistant:latest .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e ANTHROPIC_API_KEY=your_key \
  ai-assistant:latest
```

## API Endpoints

### Health Check
- `GET /` - Basic health check
- `GET /api/health` - Detailed health check

### Summarization
- `POST /api/summarize` - Generate daily summary and priority tasks
  ```json
  {
    "include_emails": true,
    "include_calendar": true,
    "include_linkedin": true,
    "include_messages": true,
    "ai_model": "openai"
  }
  ```

### Data Sources
- `GET /api/emails` - Fetch unread emails
- `GET /api/calendar` - Get today's events
- `GET /api/messages` - Retrieve messages
- `GET /api/linkedin` - Get LinkedIn notifications

See [API.md](docs/API.md) for detailed documentation.

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test
pytest tests/test_backend.py::TestHealthEndpoints::test_root_endpoint -v
```

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Google Services
GMAIL_CLIENT_ID=...
GMAIL_CLIENT_SECRET=...
CALENDAR_CLIENT_ID=...
CALENDAR_CLIENT_SECRET=...

# LinkedIn
LINKEDIN_ACCESS_TOKEN=...

# Twilio (WhatsApp)
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=...
TWILIO_PHONE_NUMBER=whatsapp:+...

# App Config
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
```

## Frontend Features

### Dashboard Components

- **Daily Summary Card** - AI-generated overview of the day
- **Priority Tasks List** - Actionable items sorted by priority
- **Email Counter** - Unread email count with click-to-expand
- **Calendar Widget** - Today's events visualization
- **Message Counter** - Incoming messages count
- **Configuration Panel** - Toggle data sources and AI model

### Responsive Design

Built with Tailwind CSS for full responsiveness:
- Mobile-first approach
- Dark theme optimized
- Smooth animations and transitions
- Touch-friendly interactive elements

## Deployment

### Deploy to Vercel (Frontend)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy frontend
cd frontend
vercel
```

### Deploy to GitHub Pages

```bash
# Build frontend
cd frontend

# Create gh-pages branch
git checkout --orphan gh-pages

# Deploy
git push origin gh-pages
```

### Deploy Backend to AWS/Azure/GCP

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed cloud deployment guides.

## Development

### Project Structure

- **Backend**: FastAPI with async/await for non-blocking operations
- **Frontend**: Vanilla JavaScript with Tailwind CSS
- **Testing**: Pytest for backend, Jest for frontend (optional)
- **Documentation**: Markdown files in `/docs`

### Adding New API Integrations

1. Create new module in `backend/integrations/`
2. Implement integration class with async methods
3. Add endpoints in `server.py`
4. Update tests in `tests/`

Example:
```python
# backend/integrations/slack_api.py
class SlackIntegration:
    async def get_messages(self):
        # Implementation
        pass
```

### Running in Development

```bash
# Terminal 1: Backend
cd backend
python -m uvicorn server:app --reload --host 0.0.0.0

# Terminal 2: Frontend
cd frontend
python -m http.server 3000

# Terminal 3: Run tests
pytest tests/ -v --watch
```

## Troubleshooting

### CORS Issues
Ensure `FRONTEND_URL` matches your frontend origin in `.env`

### API Key Errors
Check that all required environment variables are set in `.env`

### Google OAuth Issues
- Ensure credentials.json is in the backend directory
- Verify OAuth consent screen is configured in Google Cloud Console

### Port Already in Use
```bash
# Change port in frontend: python -m http.server 3001
# Change port in backend: edit API_PORT in .env
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature/your-feature`
5. Submit pull request

## Performance Tips

- **Caching**: Use Redis for frequently accessed data
- **Rate Limiting**: Implement API rate limiting for external services
- **Lazy Loading**: Load data on-demand in frontend
- **Async Operations**: Leverage FastAPI's async capabilities
- **Database**: Consider adding PostgreSQL for persistent storage

## Security Considerations

- ✅ Never commit `.env` files
- ✅ Use HTTPS in production
- ✅ Implement API authentication tokens
- ✅ Validate all user inputs
- ✅ Use environment variables for secrets
- ✅ Keep dependencies updated: `pip install --upgrade -r requirements.txt`

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Check [FAQ](docs/FAQ.md)
- Review [SETUP.md](docs/SETUP.md) for common problems

## Roadmap

- [ ] Database integration (PostgreSQL)
- [ ] User authentication system
- [ ] Email draft suggestions
- [ ] Meeting preparation notes
- [ ] Slack integration
- [ ] Mobile app (React Native)
- [ ] Real-time notifications
- [ ] Custom AI model fine-tuning
- [ ] Advanced analytics dashboard
- [ ] Multi-user support

---

Made with ❤️ by AI Assistant Team
