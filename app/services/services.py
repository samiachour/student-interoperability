from fastapi import HTTPException
from app.repositories.repositories import StudentRepository, SubjectRepository, GradeRepository


class StudentService:
    def __init__(self, db):
        self.repo = StudentRepository(db)

    def list(self, search=None):
        return self.repo.list(search)

    def get(self, student_id):
        item = self.repo.get(student_id)
        if not item:
            raise HTTPException(404, "Student not found")
        return item

    def create(self, data):
        return self.repo.create(data)

    def update(self, student_id, data):
        return self.repo.update(self.get(student_id), data)

    def delete(self, student_id):
        self.repo.delete(self.get(student_id))


class SubjectService:
    def __init__(self, db):
        self.repo = SubjectRepository(db)

    def list(self):
        return self.repo.list()

    def get(self, subject_id):
        item = self.repo.get(subject_id)
        if not item:
            raise HTTPException(404, "Subject not found")
        return item

    def create(self, data):
        return self.repo.create(data)

    def update(self, subject_id, data):
        return self.repo.update(self.get(subject_id), data)

    def delete(self, subject_id):
        self.repo.delete(self.get(subject_id))


class GradeService:
    def __init__(self, db):
        self.repo = GradeRepository(db)
        self.student_service = StudentService(db)
        self.subject_service = SubjectService(db)

    def list(self):
        return self.repo.list()

    def get(self, grade_id):
        item = self.repo.get(grade_id)
        if not item:
            raise HTTPException(404, "Grade not found")
        return item

    def create(self, data):
        self.student_service.get(data.etudiant_id)
        self.subject_service.get(data.matiere_id)
        return self.repo.create(data)

    def update(self, grade_id, data):
        return self.repo.update(self.get(grade_id), data)

    def delete(self, grade_id):
        self.repo.delete(self.get(grade_id))

    def student_grades(self, student_id):
        self.student_service.get(student_id)
        return self.repo.list_for_student(student_id)

    def subject_grades(self, subject_id):
        self.subject_service.get(subject_id)
        return self.repo.list_for_subject(subject_id)


class ResultService:
    def __init__(self, db):
        self.db = db
        self.grades = GradeService(db)
        self.student_service = StudentService(db)

    def student_result(self, student_id):
        student = self.student_service.get(student_id)
        grades = self.grades.student_grades(student_id)
        if not grades:
            return {"student": student, "average": None, "weighted_average": None,
                    "credits": 0, "validated_subjects": [], "validated": False}

        average = sum(g.note for g in grades) / len(grades)
        weighted_sum = sum(g.note * g.subject.coefficient for g in grades)
        weight = sum(g.subject.coefficient for g in grades)
        weighted = weighted_sum / weight if weight else None
        validated = []
        for grade in grades:
            if grade.note >= 10:
                validated.append(grade.subject)
        credits = sum(subject.credits for subject in validated)
        return {"student": student, "average": round(average, 2),
                "weighted_average": round(weighted, 2) if weighted is not None else None,
                "credits": credits, "validated_subjects": validated,
                "validated": all(g.note >= 10 for g in grades)}
