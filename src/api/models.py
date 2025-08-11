from pydantic import BaseModel
from typing import List, Dict, Optional

class PersonaRequest(BaseModel):
    reddit_url: str

class Citation(BaseModel):
    type: str
    id: Optional[str]
    url: Optional[str]
    title: Optional[str] = None
    body: Optional[str] = None

class PersonaProfile(BaseModel):
    summary: str
    sentiment: List[Dict]
    topics: List[str]
    citations: List[Citation]

class PersonaResponse(BaseModel):
    persona: str  # Formatted output (Markdown or plain text)
