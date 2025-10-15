from pydantic import BaseModel
from typing import Optional

class DocumentResponse(BaseModel):
    doc_id: str
    filename: str
    upload_time: str
    extraction_status: str
    message: str

class ProcessResponse(BaseModel):
    doc_id: str
    filename: str
    status: str
    message: str