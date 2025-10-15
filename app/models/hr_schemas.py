from pydantic import BaseModel
from typing import List, Optional

class SearchRequest(BaseModel):
    job_id: str
    skills: List[str]
    top_k: Optional[int] = 10

class CandidateInfo(BaseModel):
    doc_id: str
    filename: str
    name: str
    phone: str
    email: str
    current_company: str
    matching_skills: str
    experience_years: str
    match_score: int
    resume_summary: Optional[str] = None

class SearchResponse(BaseModel):
    candidates: List[CandidateInfo]
    total_found: int
    message: str
    markdown_report: Optional[str] = None