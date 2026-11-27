from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade


class StudentRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, search=None):
        query = self.db.query(Student)
        if search:
            pattern = f"%{search}%"
            query = query.filter(or_(Student.nom.ilike(pattern), Student.prenom.ilike(pattern),
                                     Student.matricule.ilike(pattern), Student.email.ilike(pattern)))
        return query.order_by(Student.id).all()

    def get(self, student_id):
        return self.db.get(Student, student_id)

    def create(self, data):
        item = Student(**data.model_dump())
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item, data):
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item):
        self.db.delete(item)
        self.db.commit()


class SubjectRepository:
    def __init__(self, db):
        self.db = db

    def list(self):
        return self.db.query(Subject).order_by(Subject.id).all()

    def get(self, subject_id):
        return self.db.get(Subject, subject_id)

    def create(self, data):
        item = Subject(**data.model_dump())
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item, data):
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item):
        self.db.delete(item)
        self.db.commit()


class GradeRepository:
    def __init__(self, db):
        self.db = db

    def list(self):
        return self.db.query(Grade).order_by(Grade.id).all()

    def get(self, grade_id):
        return self.db.get(Grade, grade_id)

    def list_for_student(self, student_id):
        return self.db.query(Grade).filter(Grade.etudiant_id == student_id).all()

    def list_for_subject(self, subject_id):
        return self.db.query(Grade).filter(Grade.matiere_id == subject_id).all()

    def create(self, data):
        item = Grade(**data.model_dump())
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item, data):
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item):
        self.db.delete(item)
        self.db.commit()
