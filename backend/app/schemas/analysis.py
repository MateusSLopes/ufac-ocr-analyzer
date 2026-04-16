from pydantic import BaseModel
from typing import List, Optional

class PendingDisciplineResponse(BaseModel):
    id: int
    discipline_name: str

    class Config:
        from_attributes = True

class AnalysisResponse(BaseModel):
    id: int
    document_id: int
    matricula: str
    student_name: str
    course_name: str
    required_credits: int
    fulfilled_credits: int
    required_hours: int
    fulfilled_hours: int
    
    pending_disciplines: List[PendingDisciplineResponse] = []

    class Config:
        from_attributes = True
