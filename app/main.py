
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.database import init_db, get_session
from app.models import Note, NoteCreate, NoteUpdate

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Notes API", lifespan=lifespan)

@app.post("/notes", response_model=Note, status_code=201)
def create_note(data: NoteCreate, session: Session = Depends(get_session)):
    note = Note.model_validate(data)
    session.add(note)
    session.commit()
    session.refresh(note)
    return note

@app.get("/notes", response_model=list[Note])
def list_notes(
    tag: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_session),
):
    stmt = select(Note)
    if tag:
        stmt = stmt.where(Note.tag == tag)
    if q:
        stmt = stmt.where(Note.title.contains(q) | Note.content.contains(q))
    stmt = stmt.order_by(Note.created_at.desc()).offset(offset).limit(limit)
    return session.exec(stmt).all()

@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int, session: Session = Depends(get_session)):
    note = session.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.patch("/notes/{note_id}", response_model=Note)
def update_note(note_id: int, data: NoteUpdate, session: Session = Depends(get_session)):
    note = session.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.sqlmodel_update(data.model_dump(exclude_unset=True))
    session.add(note)
    session.commit()
    session.refresh(note)
    return note

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int, session: Session = Depends(get_session)):
    note = session.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    session.delete(note)
    session.commit()