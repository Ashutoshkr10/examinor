"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ============================================================================
# Attempt Schemas
# ============================================================================

class AttemptStartRequest(BaseModel):
    """Request to start a new exam attempt."""
    subject_id: Optional[int] = Field(None, description="Filter MCQs by subject")
    num_questions: int = Field(10, ge=1, le=100, description="Number of questions in this attempt")
    topic_ids: Optional[List[int]] = Field(None, description="Filter MCQs by specific topics")


class AttemptStartResponse(BaseModel):
    """Response after starting an attempt."""
    attempt_id: int
    total_questions: int
    start_time: str
    message: str


# ============================================================================
# MCQ Schemas
# ============================================================================

class MCQOption(BaseModel):
    """Single MCQ option without explanation (for exam)."""
    index: int
    text: str


class MCQNextResponse(BaseModel):
    """Response for next MCQ in attempt."""
    mcq_id: int
    question_number: int
    total_questions: int
    question_text: str
    options: List[MCQOption]
    type: str
    topic: str


class MCQSubmitRequest(BaseModel):
    """Request to submit an answer."""
    attempt_id: int
    mcq_id: int
    selected_option_index: int = Field(..., ge=0, le=3)


class MCQOptionWithExplanation(BaseModel):
    """MCQ option with explanation (for feedback)."""
    index: int
    text: str
    explanation: str


class MCQExplanation(BaseModel):
    """Detailed explanation after submission."""
    selected: str
    all_options: List[MCQOptionWithExplanation]


class MCQSubmitResponse(BaseModel):
    """Response after submitting an answer."""
    is_correct: bool
    correct_option_index: int
    explanation: MCQExplanation


# ============================================================================
# Summary Schemas
# ============================================================================

class TopicPerformance(BaseModel):
    """Performance for a specific topic."""
    topic: str
    total: int
    correct: int
    accuracy: float


class ResponseDetail(BaseModel):
    """Details of a single response."""
    question_number: int
    mcq_id: int
    question_text: str
    selected_option: int
    correct_option: int
    is_correct: bool
    topic: str


class AttemptSummaryResponse(BaseModel):
    """Comprehensive summary of an attempt."""
    attempt_id: int
    start_time: str
    end_time: Optional[str]
    total_questions: int
    answered_questions: int
    correct_answers: int
    accuracy: float
    topic_wise_performance: List[TopicPerformance]
    responses: List[ResponseDetail]
