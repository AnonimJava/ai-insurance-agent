import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from app.models import ClaimAnalysis

load_dotenv()

client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


async def process_claim(message: str):

    response = await client.chat.completions.create(
        model="gpt-4.1-mini",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": """
You are an AI insurance claims assistant.

Analyze the customer's insurance claim.

Return JSON with exactly these fields:

claim_type
incident
damaged_items
urgency
confidence
missing_information
human_review_required
recommended_action

Important:
You must NEVER make a final insurance coverage decision.

If important information is missing or the case is uncertain,
set human_review_required to true.

confidence must be between 0 and 1.
"""
            },
            {
                "role": "user",
                "content": message
            }
        ]
    )

    data = json.loads(response.choices[0].message.content)

    return ClaimAnalysis(**data).model_dump()