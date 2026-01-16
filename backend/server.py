from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv
import logging

# Import integrations
from integrations.gmail_api import GmailIntegration
from integrations.calendar_api import CalendarIntegration
from integrations.linkedin_api import LinkedInIntegration
from integrations.twilio_integration import TwilioIntegration
from integrations.ai_summarizer import AISummarizer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Personal AI Assistant API",
    description="AI-powered personal assistant for daily task summarization",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize integrations
gmail = GmailIntegration()
calendar = CalendarIntegration()
linkedin = LinkedInIntegration()
twilio = TwilioIntegration()
summarizer = AISummarizer()

# Pydantic models
class SummarizationRequest(BaseModel):
    include_emails: bool = True
    include_calendar: bool = True
    include_linkedin: bool = True
    include_messages: bool = True
    ai_model: str = "openai"  # openai or claude

class DailyPlanResponse(BaseModel):
    daily_summary: str
    priority_tasks: List[str]
    email_count: int
    upcoming_events: List[str]
    messages_count: int
    generated_at: str

class HealthResponse(BaseModel):
    status: str
    version: str

# Routes
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }

@app.post("/api/summarize", response_model=DailyPlanResponse)
async def get_daily_summary(request: SummarizationRequest, background_tasks: BackgroundTasks):
    """
    Get AI-summarized daily tasks and priorities
    
    Returns:
    - daily_summary: AI-generated summary of all tasks
    - priority_tasks: List of prioritized actions
    - email_count: Number of emails processed
    - upcoming_events: Calendar events for today
    - messages_count: WhatsApp/messages count
    """
    try:
        emails = []
        events = []
        linkedin_updates = []
        messages = []

        # Fetch data from various sources
        if request.include_emails:
            try:
                emails = await gmail.get_unread_emails()
                logger.info(f"Fetched {len(emails)} emails")
            except Exception as e:
                logger.error(f"Error fetching emails: {e}")

        if request.include_calendar:
            try:
                events = await calendar.get_today_events()
                logger.info(f"Fetched {len(events)} calendar events")
            except Exception as e:
                logger.error(f"Error fetching calendar events: {e}")

        if request.include_linkedin:
            try:
                linkedin_updates = await linkedin.get_notifications()
                logger.info(f"Fetched {len(linkedin_updates)} LinkedIn notifications")
            except Exception as e:
                logger.error(f"Error fetching LinkedIn updates: {e}")

        if request.include_messages:
            try:
                messages = await twilio.get_messages()
                logger.info(f"Fetched {len(messages)} messages")
            except Exception as e:
                logger.error(f"Error fetching messages: {e}")

        # Summarize using AI
        summary = await summarizer.generate_summary(
            emails=emails,
            events=events,
            linkedin_updates=linkedin_updates,
            messages=messages,
            model=request.ai_model
        )

        # Extract priority tasks
        priority_tasks = summary.get("priority_tasks", [])
        daily_summary = summary.get("summary", "")

        return DailyPlanResponse(
            daily_summary=daily_summary,
            priority_tasks=priority_tasks,
            email_count=len(emails),
            upcoming_events=[event.get("summary", "Event") for event in events],
            messages_count=len(messages),
            generated_at=summary.get("timestamp", "")
        )

    except Exception as e:
        logger.error(f"Error in summarization: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/emails")
async def get_emails():
    """Get unread emails"""
    try:
        emails = await gmail.get_unread_emails()
        return {
            "status": "success",
            "count": len(emails),
            "emails": emails
        }
    except Exception as e:
        logger.error(f"Error fetching emails: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/calendar")
async def get_calendar_events():
    """Get today's calendar events"""
    try:
        events = await calendar.get_today_events()
        return {
            "status": "success",
            "count": len(events),
            "events": events
        }
    except Exception as e:
        logger.error(f"Error fetching calendar: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/messages")
async def get_messages():
    """Get WhatsApp messages"""
    try:
        messages = await twilio.get_messages()
        return {
            "status": "success",
            "count": len(messages),
            "messages": messages
        }
    except Exception as e:
        logger.error(f"Error fetching messages: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/linkedin")
async def get_linkedin_notifications():
    """Get LinkedIn notifications"""
    try:
        notifications = await linkedin.get_notifications()
        return {
            "status": "success",
            "count": len(notifications),
            "notifications": notifications
        }
    except Exception as e:
        logger.error(f"Error fetching LinkedIn notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "gmail": "connected",
            "calendar": "connected",
            "twilio": "connected",
            "linkedin": "connected",
            "ai": "ready"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
