
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from requests.exceptions import RequestException

from . import models, schemas
from .database import Base, engine, get_db
from .ai import ask_ollama

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Local AI-Powered CRUD API",
    description="FastAPI, SQLite, SQLAlchemy and Ollama Integration",
    version="1.0.0"
)

# ---------------- HOME AND HEALTH ----------------

@app.get("/")
def home():
    return {
        "message": "Local AI API is running!",
        "status": "success"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

# ---------------- NOTES CRUD ----------------

@app.post("/notes", response_model=schemas.NoteOut, status_code=201)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

@app.get("/notes", response_model=list[schemas.NoteOut])
def get_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()

@app.get("/notes/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.put("/notes/{note_id}", response_model=schemas.NoteOut)
def update_note(note_id: int, data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()
    return {"message": "Note deleted successfully"}

# ---------------- AI QUESTION ENDPOINT ----------------

@app.post("/ai/ask")
def ask_ai(data: schemas.AIQuestion, db: Session = Depends(get_db)):

    try:
        answer = ask_ollama(data.question)

    except (RuntimeError, RequestException) as error:
        raise HTTPException(
            status_code=503,
            detail=f"AI service unavailable: {error}"
        )

    history = models.AIHistory(
        question=data.question,
        answer=answer
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "id": history.id,
        "question": history.question,
        "answer": history.answer
    }

# ---------------- AI HISTORY ENDPOINT ----------------

@app.get("/ai/history")
def get_ai_history(db: Session = Depends(get_db)):

    history = (
        db.query(models.AIHistory)
        .order_by(models.AIHistory.id.desc())
        .all()
    )

    return history

# ---------------- SINGLE AI HISTORY ----------------

@app.get("/ai/history/{history_id}")
def get_single_ai_history(
    history_id: int,
    db: Session = Depends(get_db)
):

    history = db.get(models.AIHistory, history_id)

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="AI history not found"
        )

    return history



