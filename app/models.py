from datetime import datetime, timezone
from typing import Optional
from sqlmodel import SQLModel, Field

class NoteBase(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    tag: Optional[str] = Field(default=None, max_length=50)

class Note(NoteBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class NoteCreate(NoteBase):
    pass

class NoteUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[str] = None
    tag: Optional[str] = Field(default=None, max_length=50)