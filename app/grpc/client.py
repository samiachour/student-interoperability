import grpc
import app.grpc.university_pb2 as pb2
import app.grpc.university_pb2_grpc as pb2_grpc


def main():
    with grpc.insecure_channel("localhost:50051") as channel:
        student_stub = pb2_grpc.StudentServiceStub(channel)
        result_stub = pb2_grpc.ResultServiceStub(channel)
        students = student_stub.ListStudents(pb2.ListStudentsRequest())
        print("Étudiants:", [(s.id, s.nom, s.prenom) for s in students.students])
        if students.students:
            student_id = students.students[0].id
            student = student_stub.GetStudent(pb2.GetStudentRequest(student_id=student_id))
            result = result_stub.GetStudentResult(pb2.StudentResultRequest(student_id=student_id))
            print("Student:", student.nom, student.prenom)
            print("Résultat:", result.average, result.credits, result.validated)


if __name__ == "__main__":
    main()
