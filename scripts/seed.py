import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.database import create_database, SessionLocal
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade


def seed():
    create_database()
    with SessionLocal() as db:
        if db.query(Student).count():
            print("Database already seeded.")
            return

        students = [
            Student(matricule=f"2026-{i:03}", nom=f"Nom{i}", prenom=f"Prenom{i}",
                    email=f"etudiant{i}@univ.example", date_naissance=date(2005, (i % 12) + 1, (i % 28) + 1),
                    classe="L3 Informatique")
            for i in range(1, 11)
        ]
        subjects = [
            Subject(code="ALG", nom="Algèbre", description="Structures algébriques", coefficient=2.0, credits=5),
            Subject(code="BDD", nom="Bases de données", description="Modèles relationnels", coefficient=2.5, credits=6),
            Subject(code="WEB", nom="Développement Web", description="Applications web", coefficient=2.0, credits=5),
            Subject(code="NET", nom="Réseaux", description="Protocoles réseaux", coefficient=1.5, credits=4),
            Subject(code="IA", nom="Intelligence artificielle", description="Introduction à l'IA", coefficient=2.0, credits=5),
        ]
        db.add_all(students + subjects)
        db.commit()

        for student in students:
            for subject in subjects:
                index = student.id
                base = 14 if index <= 5 else 8
                note = max(5, min(20, base + ((index + subject.id) % 5) - 1))
                db.add(Grade(etudiant_id=student.id, matiere_id=subject.id, note=note,
                             session="Session 1", annee_universitaire="2025-2026"))
        db.commit()
        print("Seeded 10 students, 5 subjects and 50 grades.")


if __name__ == "__main__":
    seed()
