import json
import logging

import anthropic

from app.config import settings

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self) -> None:
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model

    def categorize_expense(
        self, description: str, merchant: str | None, amount: float, categories: list[str]
    ) -> dict:
        """Use AI to suggest a category for an expense."""
        categories_str = ", ".join(categories)
        prompt = (
            f"Categorize this expense into one of these categories: [{categories_str}].\n\n"
            f"Expense details:\n"
            f"- Description: {description}\n"
            f"- Merchant: {merchant or 'Unknown'}\n"
            f"- Amount: ${amount:.2f}\n\n"
            f"Respond with ONLY valid JSON in this format:\n"
            f'{{"category": "<category_name>", "confidence": <0.0-1.0>}}'
        )

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=100,
                messages=[{"role": "user", "content": prompt}],
            )
            result = json.loads(message.content[0].text)
            return {
                "category": result.get("category", ""),
                "confidence": float(result.get("confidence", 0.0)),
            }
        except Exception:
            logger.exception("AI categorization failed")
            return {"category": "", "confidence": 0.0}

    def generate_spending_insights(
        self, expenses_summary: dict
    ) -> dict:
        """Generate AI-powered spending insights from expense data."""
        prompt = (
            "Analyze this spending data and provide actionable insights.\n\n"
            f"Spending summary:\n{json.dumps(expenses_summary, indent=2, default=str)}\n\n"
            "Respond with ONLY valid JSON in this format:\n"
            "{\n"
            '  "summary": "<brief overall summary>",\n'
            '  "trends": ["<trend 1>", "<trend 2>"],\n'
            '  "recommendations": ["<recommendation 1>", "<recommendation 2>"]\n'
            "}"
        )

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            return json.loads(message.content[0].text)
        except Exception:
            logger.exception("AI insights generation failed")
            return {
                "summary": "Unable to generate insights at this time.",
                "trends": [],
                "recommendations": [],
            }

    def parse_expenses_from_text(self, text: str) -> list[dict]:
        """Parse free-text expense descriptions into structured data using AI."""
        prompt = (
            "Parse the following text into individual expenses. "
            "Extract the amount, description, merchant (if mentioned), and date (if mentioned).\n\n"
            f"Text: {text}\n\n"
            "Respond with ONLY a valid JSON array of objects:\n"
            "[{\n"
            '  "amount": <number>,\n'
            '  "description": "<description>",\n'
            '  "merchant": "<merchant or null>",\n'
            '  "date": "<ISO date or null>"\n'
            "}]"
        )

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}],
            )
            return json.loads(message.content[0].text)
        except Exception:
            logger.exception("AI expense parsing failed")
            return []


ai_service = AIService()
