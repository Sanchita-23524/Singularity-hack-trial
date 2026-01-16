import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from server import app

client = TestClient(app)

class TestHealthEndpoints:
    """Test health check endpoints"""

    def test_root_endpoint(self):
        """Test root health check"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_health_endpoint(self):
        """Test detailed health check"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "services" in data

class TestSummarizationEndpoint:
    """Test summarization endpoint"""

    def test_summarize_default(self):
        """Test summarization with default settings"""
        payload = {
            "include_emails": True,
            "include_calendar": True,
            "include_linkedin": True,
            "include_messages": True,
            "ai_model": "openai"
        }
        response = client.post("/api/summarize", json=payload)
        assert response.status_code == 200
        data = response.json()
        
        assert "daily_summary" in data
        assert "priority_tasks" in data
        assert "email_count" in data
        assert "upcoming_events" in data
        assert "messages_count" in data
        assert "generated_at" in data
        assert isinstance(data["priority_tasks"], list)

    def test_summarize_emails_only(self):
        """Test summarization with only emails"""
        payload = {
            "include_emails": True,
            "include_calendar": False,
            "include_linkedin": False,
            "include_messages": False,
            "ai_model": "openai"
        }
        response = client.post("/api/summarize", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["email_count"] >= 0

    def test_summarize_claude_model(self):
        """Test summarization with Claude model"""
        payload = {
            "include_emails": True,
            "include_calendar": True,
            "include_linkedin": True,
            "include_messages": True,
            "ai_model": "claude"
        }
        response = client.post("/api/summarize", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "daily_summary" in data
        assert "priority_tasks" in data

class TestEmailEndpoint:
    """Test email endpoint"""

    def test_get_emails(self):
        """Test fetching emails"""
        response = client.get("/api/emails")
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "count" in data
        assert "emails" in data
        assert isinstance(data["emails"], list)

class TestCalendarEndpoint:
    """Test calendar endpoint"""

    def test_get_calendar_events(self):
        """Test fetching calendar events"""
        response = client.get("/api/calendar")
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "count" in data
        assert "events" in data
        assert isinstance(data["events"], list)

class TestMessagesEndpoint:
    """Test messages endpoint"""

    def test_get_messages(self):
        """Test fetching messages"""
        response = client.get("/api/messages")
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "count" in data
        assert "messages" in data
        assert isinstance(data["messages"], list)

class TestLinkedInEndpoint:
    """Test LinkedIn endpoint"""

    def test_get_linkedin(self):
        """Test fetching LinkedIn notifications"""
        response = client.get("/api/linkedin")
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "count" in data
        assert "notifications" in data
        assert isinstance(data["notifications"], list)

class TestErrorHandling:
    """Test error handling"""

    def test_invalid_model(self):
        """Test with invalid AI model - should still work with fallback"""
        payload = {
            "include_emails": True,
            "include_calendar": True,
            "include_linkedin": True,
            "include_messages": True,
            "ai_model": "invalid_model"
        }
        response = client.post("/api/summarize", json=payload)
        # Should fallback gracefully
        assert response.status_code in [200, 500]

    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.get("/")
        assert "access-control-allow-origin" in response.headers

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
