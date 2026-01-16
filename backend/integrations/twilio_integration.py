import os
from typing import List
from twilio.rest import Client
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

class TwilioIntegration:
    def __init__(self):
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.phone_number = os.getenv('TWILIO_PHONE_NUMBER')
        self.client = None

        if self.account_sid and self.auth_token:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                logger.info("Twilio client initialized")
            except Exception as e:
                logger.error(f"Twilio initialization error: {e}")
        else:
            logger.warning("Twilio credentials not configured")

    async def get_messages(self) -> List[dict]:
        """Fetch WhatsApp messages from Twilio"""
        try:
            if not self.client:
                logger.warning("Twilio client not available")
                return []

            # Note: Twilio requires specific webhook setup for receiving messages
            # This is a placeholder implementation
            messages = []

            # In production, you would query messages from your Twilio account
            # Example: messages = self.client.messages.stream(limit=10)

            logger.info(f"Retrieved {len(messages)} messages")
            return messages

        except Exception as e:
            logger.error(f"Error fetching messages: {e}")
            return []

    async def send_message(self, to_number: str, body: str) -> bool:
        """Send WhatsApp message via Twilio"""
        try:
            if not self.client:
                return False

            # Note: Adjust format based on your Twilio messaging service
            message = self.client.messages.create(
                from_=self.phone_number,
                to=to_number,
                body=body
            )

            logger.info(f"Message sent with SID: {message.sid}")
            return True

        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False

    async def get_incoming_messages(self, limit: int = 10) -> List[dict]:
        """Get incoming WhatsApp messages"""
        try:
            if not self.client:
                return []

            message_list = []
            # Implement logic to retrieve messages from Twilio
            # This would typically be from a webhook or message queue

            logger.info(f"Retrieved {len(message_list)} incoming messages")
            return message_list

        except Exception as e:
            logger.error(f"Error fetching incoming messages: {e}")
            return []
