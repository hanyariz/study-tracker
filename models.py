from datetime import date
from sqlmodel import SQLModel, Field


# This defines what structure a study log must have
class StudySession(SQLModel):
    subject: str
    hours: float = Field(..., gt=0, description="Hours must be greater than 0")
    study_date: date = Field(default_factory=date.today)
    study_notes: str | None = None


# This is the database table
class StudySessionRecord(StudySession, table=True):
    id: int | None = Field(default=None, primary_key=True)