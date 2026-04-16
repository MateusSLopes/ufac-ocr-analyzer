from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    matricula = Column(String, index=True)
    student_name = Column(String)
    course_name = Column(String)
    
    required_credits = Column(Integer, default=0)
    fulfilled_credits = Column(Integer, default=0)
    
    required_hours = Column(Integer, default=0)
    fulfilled_hours = Column(Integer, default=0)

    pending_disciplines = relationship("PendingDiscipline", back_populates="analysis", cascade="all, delete-orphan")

class PendingDiscipline(Base):
    __tablename__ = "pending_disciplines"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    discipline_name = Column(String)

    analysis = relationship("Analysis", back_populates="pending_disciplines")
