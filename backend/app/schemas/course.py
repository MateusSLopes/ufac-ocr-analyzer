from pydantic import BaseModel
from typing import Optional, List
from app.schemas.discipline import DisciplineResponse

class CourseBase(BaseModel):
    name: str
    code: str
    link: Optional[str] = None

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    link: Optional[str] = None

class CourseResponse(CourseBase):
    id: int
    disciplines: List[DisciplineResponse] = []

    class Config:
        from_attributes = True
