import os
import pickle
from datetime import datetime, timedelta
from typing import List
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials as UserCredentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.api_python_client import build
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class CalendarIntegration:
    def __init__(self):
        self.service = None
        self.credentials = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Google Calendar API"""
        try:
            creds = None

            # Try to load existing credentials
            if os.path.exists('calendar_token.pickle'):
                with open('calendar_token.pickle', 'rb') as token:
                    creds = pickle.load(token)

            # If no credentials, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if os.path.exists('credentials.json'):
                        flow = InstalledAppFlow.from_client_secrets_file(
                            'credentials.json', SCOPES)
                        creds = flow.run_local_server(port=0)
                    else:
                        logger.warning("Calendar credentials not found.")
                        return

                with open('calendar_token.pickle', 'wb') as token:
                    pickle.dump(creds, token)

            self.credentials = creds
            self.service = build('calendar', 'v3', credentials=creds)
            logger.info("Google Calendar API authenticated successfully")
        except Exception as e:
            logger.error(f"Calendar authentication failed: {e}")

    async def get_today_events(self) -> List[dict]:
        """Get all events for today"""
        try:
            if not self.service:
                return []

            now = datetime.utcnow()
            today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat() + 'Z'
            today_end = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=today_start,
                timeMax=today_end,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])
            event_list = []

            for event in events:
                event_data = {
                    'id': event['id'],
                    'summary': event.get('summary', 'No Title'),
                    'start': event.get('start', {}).get('dateTime', event.get('start', {}).get('date', '')),
                    'end': event.get('end', {}).get('dateTime', event.get('end', {}).get('date', '')),
                    'description': event.get('description', ''),
                    'location': event.get('location', ''),
                    'attendees': len(event.get('attendees', []))
                }
                event_list.append(event_data)

            logger.info(f"Retrieved {len(event_list)} calendar events for today")
            return event_list

        except Exception as e:
            logger.error(f"Error fetching calendar events: {e}")
            return []

    async def get_upcoming_events(self, days: int = 7) -> List[dict]:
        """Get upcoming events for next N days"""
        try:
            if not self.service:
                return []

            now = datetime.utcnow().isoformat() + 'Z'
            future = (datetime.utcnow() + timedelta(days=days)).isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=future,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])
            event_list = []

            for event in events:
                event_data = {
                    'id': event['id'],
                    'summary': event.get('summary', 'No Title'),
                    'start': event.get('start', {}).get('dateTime', event.get('start', {}).get('date', '')),
                    'end': event.get('end', {}).get('dateTime', event.get('end', {}).get('date', '')),
                    'description': event.get('description', '')
                }
                event_list.append(event_data)

            logger.info(f"Retrieved {len(event_list)} upcoming calendar events")
            return event_list

        except Exception as e:
            logger.error(f"Error fetching upcoming events: {e}")
            return []
