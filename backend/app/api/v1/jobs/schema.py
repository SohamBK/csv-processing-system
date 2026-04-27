from typing import Optional
from pydantic import BaseModel

class UploadResponse(BaseModel):
    jobId: str

class Progress(BaseModel):
    processed: int
    total: int

class Summary(BaseModel):
    valid: int
    invalid: int

class JobStatusResponse(BaseModel):
    jobId: str
    status: str
    progress: Progress
    summary: Optional[Summary] = None

class JobResultResponse(BaseModel):
    jobId: str
    outputFile: str

class JobListItem(BaseModel):
    jobId: str
    status: str
    error: Optional[str] = None
    progress: Progress
    summary: Optional[Summary] = None