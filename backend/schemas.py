from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ActionItem(BaseModel):
    task: str
    owner: Optional[str] = "Unassigned"
    deadline: Optional[str] = "Not specified"
    priority: Optional[str] = "Medium"


class MeetingResponse(BaseModel):
    id: int
    filename: str
    status: str
    transcript: Optional[str] = None
    summary: Optional[str] = None
    key_decisions: Optional[List[str]] = None
    action_items: Optional[List[ActionItem]] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MeetingListItem(BaseModel):
    id: int
    filename: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
