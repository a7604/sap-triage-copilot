from typing import Literal, Optional

from pydantic import BaseModel, Field

Module = Literal["MM", "SD", "FI", "PP", "BASIS", "UNKNOWN"]
Priority = Literal["P1", "P2", "P3", "P4"]
Decision = Literal["suggest_fix", "need_more_info", "escalate_l2"]


class ResolutionStep(BaseModel):
    step: str
    tcode: Optional[str] = None


class TriageOutput(BaseModel):
    module: Module
    priority: Priority
    priority_reason: str
    category: str = Field(description='Short label, e.g. "Posting period closed"')
    root_cause_hypothesis: str
    missing_information: list[str]
    resolution_steps: list[ResolutionStep]
    kb_article_ids: list[str]
    confidence: float = Field(ge=0, le=1)
    decision: Decision
    escalation_reason: Optional[str] = None
    user_reply_draft: str


class TicketIn(BaseModel):
    subject: str = Field(min_length=1, max_length=300)
    body: str = Field(min_length=1, max_length=5000)
    reporter_role: str = Field(min_length=1, max_length=100)


class ReviewIn(BaseModel):
    action: Literal["approve", "edit", "reject"]
    edited_output: Optional[TriageOutput] = None
    reviewer_note: Optional[str] = Field(default=None, max_length=1000)
