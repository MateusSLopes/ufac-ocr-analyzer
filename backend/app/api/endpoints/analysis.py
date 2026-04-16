from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import SessionLocal
from app.schemas.analysis import AnalysisResponse
from app.models.analysis import Analysis

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{document_id}", response_model=AnalysisResponse)
def get_analysis_by_document(document_id: int, db: Session = Depends(get_db)):
    analysis = db.query(Analysis).filter(Analysis.document_id == document_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Análise não encontrada para este documento")
    return analysis

@router.get("/", response_model=List[AnalysisResponse])
def get_all_analyses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Analysis).offset(skip).limit(limit).all()
