import os
import pickle
import json
from typing import List
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from google.oauth2.credentials import Credentials as UserCredentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.api_python_client import build
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailIntegration:
    def __init__(self):
        self.service = None
        self.credentials = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using service account or OAuth"""
        try:
            creds = None
            
            # Try to load existing credentials
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'rb') as token:
                    creds = pickle.load(token)

            # If no credentials, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # Use credentials.json for OAuth
                    if os.path.exists('credentials.json'):
                        flow = InstalledAppFlow.from_client_secrets_file(
                            'credentials.json', SCOPES)
                        creds = flow.run_local_server(port=0)
                    else:
                        logger.warning("Gmail credentials not found. Create credentials.json with OAuth setup.")
                        return

                # Save credentials for future use
                with open('token.pickle', 'wb') as token:
                    pickle.dump(creds, token)

            self.credentials = creds
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info("Gmail API authenticated successfully")
        except Exception as e:
            logger.error(f"Gmail authentication failed: {e}")

    async def get_unread_emails(self) -> List[dict]:
        """Fetch unread emails"""
        try:
            if not self.service:
                return []

            # Get unread message IDs
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            email_list = []

            for msg in messages:
                try:
                    message = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()

                    headers = message['payload']['headers']
                    subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                    sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                    date = next((h['value'] for h in headers if h['name'] == 'Date'), '')

                    # Extract body
                    body = self._get_message_body(message)

                    email_list.append({
                        'id': msg['id'],
                        'from': sender,
                        'subject': subject,
                        'date': date,
                        'body': body[:500]  # First 500 chars
                    })
                except Exception as e:
                    logger.error(f"Error processing email {msg['id']}: {e}")
                    continue

            logger.info(f"Retrieved {len(email_list)} unread emails")
            return email_list

        except Exception as e:
            logger.error(f"Error fetching unread emails: {e}")
            return []

    def _get_message_body(self, message) -> str:
        """Extract message body from Gmail message"""
        try:
            if 'parts' in message['payload']:
                parts = message['payload']['parts']
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            import base64
                            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
            elif 'body' in message['payload'] and 'data' in message['payload']['body']:
                import base64
                return base64.urlsafe_b64decode(message['payload']['body']['data']).decode('utf-8')
            return ""
        except Exception as e:
            logger.error(f"Error extracting message body: {e}")
            return ""

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark email as read"""
        try:
            if not self.service:
                return False

            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
            return False
