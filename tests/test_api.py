from fastapi.testclient import TestClient
from app.main import app
from app.database import engine, Base


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_student_crud_and_search():
    created = client.post("/api/students", json={
        "matricule": "TEST-001", "nom": "Test", "prenom": "Alice",
        "email": "alice@test.example", "classe": "L3"
    })
    assert created.status_code == 201
    student_id = created.json()["id"]
    assert client.get("/api/students", params={"search": "Alice"}).status_code == 200
    assert client.put(f"/api/students/{student_id}", json={
        "matricule": "TEST-001", "nom": "Test2", "prenom": "Alice",
        "email": "alice@test.example", "classe": "L3"
    }).json()["nom"] == "Test2"
    assert client.delete(f"/api/students/{student_id}").status_code == 204


def test_subject_crud():
    created = client.post("/api/subjects", json={
        "code": "TST", "nom": "Test", "description": "", "coefficient": 2, "credits": 5
    })
    assert created.status_code == 201
    subject_id = created.json()["id"]
    assert client.get(f"/api/subjects/{subject_id}").status_code == 200
    assert client.delete(f"/api/subjects/{subject_id}").status_code == 204


def test_grade_and_result():
    student = client.post("/api/students", json={
        "matricule": "TEST-002", "nom": "Test", "prenom": "Bob",
        "email": "bob@test.example", "classe": "L3"
    }).json()
    subject = client.post("/api/subjects", json={
        "code": "WEB", "nom": "Web", "description": "", "coefficient": 2, "credits": 5
    }).json()
    grade = client.post("/api/grades", json={
        "etudiant_id": student["id"], "matiere_id": subject["id"], "note": 15,
        "session": "Session 1", "annee_universitaire": "2025-2026"
    })
    assert grade.status_code == 201
    assert client.get(f"/api/students/{student['id']}/average").json()["average"] == 15
    assert client.get(f"/api/students/{student['id']}/results").json()["credits"] == 5
