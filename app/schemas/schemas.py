from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class StudentCreate(BaseModel):
    matricule: str = Field(min_length=1)
    nom: str = Field(min_length=1)
    prenom: str = Field(min_length=1)
    email: EmailStr
    date_naissance: Optional[date] = None
    classe: str = Field(min_length=1)


class StudentUpdate(StudentCreate):
    pass


class StudentOut(StudentCreate):
    id: int
    model_config = {"from_attributes": True}


class SubjectCreate(BaseModel):
    code: str
    nom: str
    description: str = ""
    coefficient: float = Field(gt=0)
    credits: int = Field(gt=0)


class SubjectUpdate(SubjectCreate):
    pass


class SubjectOut(SubjectCreate):
    id: int
    model_config = {"from_attributes": True}


class GradeCreate(BaseModel):
    etudiant_id: int
    matiere_id: int
    note: float = Field(ge=0, le=20)
    session: str
    annee_universitaire: str


class GradeUpdate(BaseModel):
    note: Optional[float] = Field(default=None, ge=0, le=20)
    session: Optional[str] = None
    annee_universitaire: Optional[str] = None


class GradeOut(GradeCreate):
    id: int
    model_config = {"from_attributes": True}
