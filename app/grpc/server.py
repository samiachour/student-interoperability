import os
from concurrent import futures
from datetime import date
import grpc

from app.database import create_database, SessionLocal
from app.schemas.schemas import StudentCreate, StudentUpdate, SubjectCreate, SubjectUpdate, GradeCreate, GradeUpdate
from app.services.services import StudentService, SubjectService, GradeService, ResultService

# Generated with: python scripts/generate_grpc.py
import app.grpc.university_pb2 as pb2
import app.grpc.university_pb2_grpc as pb2_grpc


def student_message(item):
    return pb2.Student(id=item.id, matricule=item.matricule, nom=item.nom, prenom=item.prenom,
                       email=item.email, date_naissance=item.date_naissance.isoformat() if item.date_naissance else "",
                       classe=item.classe)


def subject_message(item):
    return pb2.Subject(id=item.id, code=item.code, nom=item.nom, description=item.description,
                       coefficient=item.coefficient, credits=item.credits)


def grade_message(item):
    return pb2.Grade(id=item.id, etudiant_id=item.etudiant_id, matiere_id=item.matiere_id,
                     note=item.note, session=item.session, annee_universitaire=item.annee_universitaire)


class StudentServiceImpl(pb2_grpc.StudentServiceServicer):
    def GetStudent(self, request, context):
        with SessionLocal() as db:
            try:
                return student_message(StudentService(db).get(request.student_id))
            except Exception as exc:
                context.abort(grpc.StatusCode.NOT_FOUND, str(exc))

    def ListStudents(self, request, context):
        with SessionLocal() as db:
            items = StudentService(db).list(request.search or None)
            return pb2.StudentList(students=[student_message(x) for x in items])

    def CreateStudent(self, request, context):
        with SessionLocal() as db:
            data = StudentCreate(matricule=request.matricule, nom=request.nom, prenom=request.prenom,
                                 email=request.email, date_naissance=date.fromisoformat(request.date_naissance) if request.date_naissance else None,
                                 classe=request.classe)
            return student_message(StudentService(db).create(data))

    def UpdateStudent(self, request, context):
        with SessionLocal() as db:
            values = {"matricule": request.matricule, "nom": request.nom, "prenom": request.prenom,
                      "email": request.email, "classe": request.classe}
            if request.date_naissance:
                values["date_naissance"] = date.fromisoformat(request.date_naissance)
            data = StudentUpdate.model_validate(values)
            return student_message(StudentService(db).update(request.student_id, data))

    def DeleteStudent(self, request, context):
        with SessionLocal() as db:
            StudentService(db).delete(request.student_id)
            return pb2.DeleteResponse(success=True)


class SubjectServiceImpl(pb2_grpc.SubjectServiceServicer):
    def GetSubject(self, request, context):
        with SessionLocal() as db:
            return subject_message(SubjectService(db).get(request.subject_id))

    def ListSubjects(self, request, context):
        with SessionLocal() as db:
            return pb2.SubjectList(subjects=[subject_message(x) for x in SubjectService(db).list()])

    def CreateSubject(self, request, context):
        with SessionLocal() as db:
            data = SubjectCreate(code=request.code, nom=request.nom, description=request.description,
                                 coefficient=request.coefficient, credits=request.credits)
            return subject_message(SubjectService(db).create(data))

    def UpdateSubject(self, request, context):
        with SessionLocal() as db:
            data = SubjectUpdate(code=request.code, nom=request.nom, description=request.description,
                                 coefficient=request.coefficient, credits=request.credits)
            return subject_message(SubjectService(db).update(request.subject_id, data))

    def DeleteSubject(self, request, context):
        with SessionLocal() as db:
            SubjectService(db).delete(request.subject_id)
            return pb2.DeleteResponse(success=True)


class GradeServiceImpl(pb2_grpc.GradeServiceServicer):
    def GetGrades(self, request, context):
        with SessionLocal() as db:
            return pb2.GradeList(grades=[grade_message(x) for x in GradeService(db).student_grades(request.student_id)])

    def CreateGrade(self, request, context):
        with SessionLocal() as db:
            data = GradeCreate(etudiant_id=request.etudiant_id, matiere_id=request.matiere_id,
                               note=request.note, session=request.session,
                               annee_universitaire=request.annee_universitaire)
            return grade_message(GradeService(db).create(data))

    def UpdateGrade(self, request, context):
        with SessionLocal() as db:
            data = GradeUpdate(note=request.note if request.note else None,
                               session=request.session or None,
                               annee_universitaire=request.annee_universitaire or None)
            return grade_message(GradeService(db).update(request.grade_id, data))

    def DeleteGrade(self, request, context):
        with SessionLocal() as db:
            GradeService(db).delete(request.grade_id)
            return pb2.DeleteResponse(success=True)


class ResultServiceImpl(pb2_grpc.ResultServiceServicer):
    def GetStudentResult(self, request, context):
        with SessionLocal() as db:
            r = ResultService(db).student_result(request.student_id)
            return pb2.StudentResult(
                student=student_message(r["student"]),
                average=r["average"] or 0,
                weighted_average=r["weighted_average"] or 0,
                credits=r["credits"],
                validated_subjects=[subject_message(x) for x in r["validated_subjects"]],
                validated=r["validated"],
            )


def serve():
    create_database()
    port = os.getenv("GRPC_PORT", "50051")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pb2_grpc.add_StudentServiceServicer_to_server(StudentServiceImpl(), server)
    pb2_grpc.add_SubjectServiceServicer_to_server(SubjectServiceImpl(), server)
    pb2_grpc.add_GradeServiceServicer_to_server(GradeServiceImpl(), server)
    pb2_grpc.add_ResultServiceServicer_to_server(ResultServiceImpl(), server)
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"gRPC server listening on port {port}")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
