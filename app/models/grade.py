from sqlalchemy import CheckConstraint, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Grade(Base):
    __tablename__ = "grades"
    __table_args__ = (CheckConstraint("note >= 0 AND note <= 20", name="grade_range"),)

    id = Column(Integer, primary_key=True, index=True)
    etudiant_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    matiere_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    note = Column(Float, nullable=False)
    session = Column(String, nullable=False)
    annee_universitaire = Column(String, nullable=False)

    student = relationship("Student")
    subject = relationship("Subject")
