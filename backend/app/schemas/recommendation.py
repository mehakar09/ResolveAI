
from pydantic import BaseModel, Field
from typing import Literal


class PolicyEvidence(BaseModel):
    policy_id: str
    section: str
    explanation: str


class ResolutionRecommendation(BaseModel):
    issue_summary: str

    recommended_action: Literal[
        "refund",
        "replacement",
        "repair",
        "investigation",
        "information_required",
        "escalation",
        "no_action"
    ]

    recommendation_reason: str

    policy_evidence: list[PolicyEvidence]

    escalation_required: bool

    escalation_reason: str

    missing_information: list[str]

    draft_customer_response: str
