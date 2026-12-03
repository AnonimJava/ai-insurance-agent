from pydantic import BaseModel
from typing import Optional


class ClaimAnalysis(BaseModel):
    claim_type: str
    incident: str
    damaged_items: list[str]
    urgency: str
    confidence: float
    missing_information: list[str]
    human_review_required: bool
    recommended_action: str