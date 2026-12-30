
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(title="Local AI-Powered CRUD API")


@app.get("/health")
def health():
    return {"status": "ok"}


# 1. CREATE NOTE
@app.post("/notes", response_model=schemas.NoteOut, status_code=201)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(
        title=data.title,
        content=data.content
    )

    db.add(note)
    db.commit()
    db.refresh(note)

    return note


# 2. GET ALL NOTES
@app.get("/notes", response_model=list[schemas.NoteOut])
def get_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()


# 3. GET ONE NOTE
@app.get("/notes/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return note


# 4. UPDATE NOTE
@app.put("/notes/{note_id}", response_model=schemas.NoteOut)
def update_note(
    note_id: int,
    data: schemas.NoteIn,
    db: Session = Depends(get_db)
):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note.title = data.title
    note.content = data.content

    db.commit()
    db.refresh(note)

    return note


# 5. DELETE NOTE
@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    db.delete(note)
    db.commit()

    return {"message": "Note deleted successfully"}
