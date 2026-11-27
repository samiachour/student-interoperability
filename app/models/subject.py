from sqlalchemy import Column, Float, Integer, String
from app.database import Base


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False, index=True)
    nom = Column(String, nullable=False)
    description = Column(String, default="")
    coefficient = Column(Float, nullable=False)
    credits = Column(Integer, nullable=False)
