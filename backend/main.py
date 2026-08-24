import os
import shutil
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from database import Base, engine, get_db
from models import Meeting
from schemas import MeetingResponse, MeetingListItem
from services.transcription import transcribe_audio
from services.summarization import summarize_transcript
from config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Meeting Summarizer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def process_meeting(meeting_id: int, file_path: str):
    """Background job: transcribe -> summarize -> persist."""
    from database import SessionLocal
    db = SessionLocal()
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()

    try:
        meeting.status = "transcribing"
        db.commit()

        transcript = transcribe_audio(file_path)
        meeting.transcript = transcript
        meeting.status = "summarizing"
        db.commit()

        result = summarize_transcript(transcript)
        meeting.summary = result["summary"]
        meeting.key_decisions = result["key_decisions"]
        meeting.action_items = result["action_items"]
        meeting.status = "done"
        db.commit()

    except Exception as e:
        meeting.status = "failed"
        meeting.error_message = str(e)
        db.commit()
    finally:
        db.close()


@app.post("/meetings/upload", response_model=MeetingListItem)
def upload_meeting(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    meeting = Meeting(filename=file.filename, status="pending")
    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    background_tasks.add_task(process_meeting, meeting.id, file_path)

    return meeting


@app.get("/meetings", response_model=List[MeetingListItem])
def list_meetings(db: Session = Depends(get_db)):
    return db.query(Meeting).order_by(Meeting.created_at.desc()).all()


@app.get("/meetings/{meeting_id}", response_model=MeetingResponse)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@app.delete("/meetings/{meeting_id}")
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    db.delete(meeting)
    db.commit()
    return {"detail": "Deleted"}
