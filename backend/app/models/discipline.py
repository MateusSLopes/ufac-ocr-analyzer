from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class Discipline(Base):
    __tablename__ = "disciplines"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, index=True)
    name = Column(String, index=True)
    carga_horaria = Column(Integer)
    semestre = Column(Integer)
    
    course_id = Column(Integer, ForeignKey("courses.id"))

    course = relationship("Course", back_populates="disciplines")
