import os
from typing import List, Dict, Optional
from datetime import datetime
import openai
from anthropic import Anthropic
from dotenv import load_dotenv
import logging
import json

load_dotenv()
logger = logging.getLogger(__name__)

class AISummarizer:
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.claude_api_key = os.getenv('ANTHROPIC_API_KEY')
        
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        self.claude_client = None
        if self.claude_api_key:
            self.claude_client = Anthropic(api_key=self.claude_api_key)

    async def generate_summary(
        self,
        emails: List[dict] = None,
        events: List[dict] = None,
        linkedin_updates: List[dict] = None,
        messages: List[dict] = None,
        model: str = "openai"
    ) -> Dict[str, any]:
        """Generate AI summary and priority tasks"""
        try:
            # Prepare context
            context = self._prepare_context(emails, events, linkedin_updates, messages)

            if model == "claude":
                summary = await self._summarize_with_claude(context)
            else:
                summary = await self._summarize_with_openai(context)

            return summary

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return {
                "summary": "Unable to generate summary at this time",
                "priority_tasks": [],
                "timestamp": datetime.now().isoformat()
            }

    def _prepare_context(
        self,
        emails: List[dict] = None,
        events: List[dict] = None,
        linkedin_updates: List[dict] = None,
        messages: List[dict] = None
    ) -> str:
        """Prepare text context for AI summarization"""
        context = "Daily AI Assistant Report\n" + "=" * 50 + "\n\n"

        if emails:
            context += f"EMAILS ({len(emails)} unread):\n"
            for email in emails[:5]:  # Top 5
                context += f"- From: {email.get('from', 'Unknown')}\n"
                context += f"  Subject: {email.get('subject', 'No subject')}\n"
                context += f"  Preview: {email.get('body', '')[:100]}...\n\n"

        if events:
            context += f"\nCALENDAR EVENTS ({len(events)} today):\n"
            for event in events:
                context += f"- {event.get('summary', 'Event')}\n"
                context += f"  Time: {event.get('start', '')}\n"
                context += f"  Location: {event.get('location', 'N/A')}\n"

        if messages:
            context += f"\nMESSAGES ({len(messages)} unread):\n"
            for msg in messages[:5]:
                context += f"- {msg.get('from', 'Unknown')}: {msg.get('body', '')[:100]}...\n"

        if linkedin_updates:
            context += f"\nLINKEDIN UPDATES:\n"
            for update in linkedin_updates[:3]:
                context += f"- {update.get('type', 'Update')}: {update.get('message', '')}\n"

        return context

    async def _summarize_with_openai(self, context: str) -> Dict[str, any]:
        """Summarize using OpenAI GPT"""
        try:
            if not self.openai_api_key:
                logger.warning("OpenAI API key not configured")
                return self._default_summary()

            prompt = f"""Based on the following daily information, create a concise summary and list priority tasks.

{context}

Please provide:
1. A brief summary of the day's key activities (2-3 sentences)
2. A JSON array of priority tasks to complete today (max 5-7 items)

Format your response as:
SUMMARY: [summary text]
PRIORITY_TASKS: [{"task": "Task name", "priority": "high/medium/low"}, ...]"""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant that summarizes daily tasks and creates priority lists."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )

            result = response.choices[0].message.content
            return self._parse_summary_response(result)

        except Exception as e:
            logger.error(f"OpenAI summarization error: {e}")
            return self._default_summary()

    async def _summarize_with_claude(self, context: str) -> Dict[str, any]:
        """Summarize using Claude (Anthropic)"""
        try:
            if not self.claude_client:
                logger.warning("Claude client not configured")
                return self._default_summary()

            prompt = f"""Based on the following daily information, create a concise summary and list priority tasks.

{context}

Please provide:
1. A brief summary of the day's key activities (2-3 sentences)
2. A JSON array of priority tasks to complete today (max 5-7 items)

Format your response as:
SUMMARY: [summary text]
PRIORITY_TASKS: [{"task": "Task name", "priority": "high/medium/low"}, ...]"""

            message = self.claude_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            result = message.content[0].text
            return self._parse_summary_response(result)

        except Exception as e:
            logger.error(f"Claude summarization error: {e}")
            return self._default_summary()

    def _parse_summary_response(self, response: str) -> Dict[str, any]:
        """Parse AI response into structured format"""
        try:
            summary = ""
            priority_tasks = []

            lines = response.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('SUMMARY:'):
                    summary = line.replace('SUMMARY:', '').strip()
                elif line.startswith('PRIORITY_TASKS:'):
                    tasks_str = line.replace('PRIORITY_TASKS:', '').strip()
                    try:
                        priority_tasks = json.loads(tasks_str)
                        if isinstance(priority_tasks, list):
                            priority_tasks = [t.get('task', str(t)) for t in priority_tasks]
                    except:
                        priority_tasks = tasks_str.split(',')[:5]

            if not summary:
                summary = response[:200]

            return {
                "summary": summary,
                "priority_tasks": priority_tasks[:7],
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error parsing summary response: {e}")
            return self._default_summary()

    def _default_summary(self) -> Dict[str, any]:
        """Return default summary if AI fails"""
        return {
            "summary": "Review your emails, calendar, and messages for today's priorities",
            "priority_tasks": [
                "Check unread emails",
                "Review calendar events",
                "Follow up on pending messages"
            ],
            "timestamp": datetime.now().isoformat()
        }
