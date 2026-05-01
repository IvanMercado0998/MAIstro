"""Pydantic models for request/response validation."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PitchFrame(BaseModel):
    """A single pitch estimation frame."""
    timestamp: float
    frequency: float
    confidence: float


class SheetMetadata(BaseModel):
    """Metadata about an uploaded sheet."""
    sheet_id: str
    filename: str
    notes_count: int
    duration_seconds: float
    difficulty_score: Optional[float] = None
    uploaded_at: datetime


class PracticeSession(BaseModel):
    """A practice session record."""
    session_id: str
    sheet_id: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    pitch_accuracy: Optional[float] = None
    timing_drift_ms: Optional[float] = None
    mistakes: int = 0


class FeedbackMessage(BaseModel):
    """Real-time feedback from the system."""
    type: str  # "pitch_error", "timing_error", "success"
    note_index: int
    frequency_expected: float
    frequency_actual: Optional[float] = None
    message: str
    timestamp: float


class ConfigPayload(BaseModel):
    """Configuration for practice session."""
    tempo: int = 120
    enable_metronome: bool = True
    enable_feedback: bool = True
