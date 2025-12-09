from pydantic import BaseModel
from typing import List, Optional

class Precedent(BaseModel):
    id: str
    tribunal: str
    type: str
    tema: str
    tese: str
    summary: str
    status: str
    url: str

class SearchRequest(BaseModel):
    case_text: str
    limit: int = 3

class SearchResult(BaseModel):
    precedent: Precedent
    similarity: float
    explanation: Optional[str] = None
