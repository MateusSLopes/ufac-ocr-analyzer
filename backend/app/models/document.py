from sqlalchemy import Column, Integer, String, Text
from app.db.base_class import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    status = Column(String, default="PENDENTE", index=True)  # PENDENTE, PROCESSANDO, CONCLUIDO, ERRO
    extracted_text = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
