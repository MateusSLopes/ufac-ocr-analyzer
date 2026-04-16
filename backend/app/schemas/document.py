from pydantic import BaseModel
from typing import Optional

class DocumentResponse(BaseModel):
    id: int
    filename: str
    status: str
    extracted_text: Optional[str] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True
