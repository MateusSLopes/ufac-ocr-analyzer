from pydantic import BaseModel
from typing import Optional

class DisciplineBase(BaseModel):
    code: str
    name: str
    carga_horaria: int
    semestre: int
    course_id: int

class DisciplineCreate(DisciplineBase):
    pass

class DisciplineUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    carga_horaria: Optional[int] = None
    semestre: Optional[int] = None
    course_id: Optional[int] = None

class DisciplineResponse(DisciplineBase):
    id: int

    class Config:
        from_attributes = True
