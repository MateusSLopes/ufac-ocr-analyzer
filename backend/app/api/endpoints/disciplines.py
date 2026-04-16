from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import SessionLocal
from app.schemas.discipline import DisciplineResponse, DisciplineCreate, DisciplineUpdate
from app.models.discipline import Discipline
from app.models.course import Course

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=DisciplineResponse)
def create_discipline(discipline: DisciplineCreate, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == discipline.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Referenced Course not found")
        
    new_disc = Discipline(**discipline.model_dump())
    db.add(new_disc)
    db.commit()
    db.refresh(new_disc)
    return new_disc

@router.post("/bulk", response_model=List[DisciplineResponse])
def bulk_create_disciplines(disciplines: List[DisciplineCreate], db: Session = Depends(get_db)):
    if not disciplines:
        return []
        
    course_ids = {d.course_id for d in disciplines}
    existing_courses = db.query(Course.id).filter(Course.id.in_(course_ids)).all()
    existing_course_ids = {c[0] for c in existing_courses}
    
    missing_courses = course_ids - existing_course_ids
    if missing_courses:
        raise HTTPException(status_code=404, detail=f"Referenced Courses not found: {missing_courses}")
        
    new_discs = [Discipline(**d.model_dump()) for d in disciplines]
    db.add_all(new_discs)
    db.commit()
    
    for disc in new_discs:
        db.refresh(disc)
        
    return new_discs

@router.get("/", response_model=List[DisciplineResponse])
def get_disciplines(skip: int = 0, limit: int = 100, course_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Discipline)
    if course_id:
        query = query.filter(Discipline.course_id == course_id)
    return query.offset(skip).limit(limit).all()

@router.get("/{discipline_id}", response_model=DisciplineResponse)
def get_discipline(discipline_id: int, db: Session = Depends(get_db)):
    disc = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not disc:
        raise HTTPException(status_code=404, detail="Discipline not found")
    return disc

@router.patch("/{discipline_id}", response_model=DisciplineResponse)
def update_discipline(discipline_id: int, discipline: DisciplineUpdate, db: Session = Depends(get_db)):
    db_disc = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not db_disc:
        raise HTTPException(status_code=404, detail="Discipline not found")
        
    if discipline.course_id is not None:
        course = db.query(Course).filter(Course.id == discipline.course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Referenced Course not found")
            
    update_data = discipline.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_disc, key, value)
        
    db.commit()
    db.refresh(db_disc)
    return db_disc

@router.delete("/{discipline_id}")
def delete_discipline(discipline_id: int, db: Session = Depends(get_db)):
    disc = db.query(Discipline).filter(Discipline.id == discipline_id).first()
    if not disc:
        raise HTTPException(status_code=404, detail="Discipline not found")
    
    db.delete(disc)
    db.commit()
    return {"message": "Discipline deleted successfully"}
