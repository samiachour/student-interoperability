import strawberry
from strawberry.fastapi import GraphQLRouter
from app.database import SessionLocal
from app.services.services import StudentService, SubjectService, GradeService, ResultService
from app.schemas.schemas import StudentCreate, StudentUpdate, SubjectCreate, SubjectUpdate, GradeCreate, GradeUpdate


@strawberry.type
class StudentType:
    id: int
    matricule: str
    nom: str
    prenom: str
    email: str
    classe: str

    @strawberry.field
    def grades(self) -> list["GradeType"]:
        with SessionLocal() as db:
            return [GradeType.from_model(g) for g in GradeService(db).student_grades(self.id)]


@strawberry.type
class SubjectType:
    id: int
    code: str
    nom: str
    description: str
    coefficient: float
    credits: int


@strawberry.type
class GradeType:
    id: int
    etudiant_id: int
    matiere_id: int
    note: float
    session: str
    annee_universitaire: str

    @strawberry.field
    def student(self) -> StudentType:
        with SessionLocal() as db:
            item = StudentService(db).get(self.etudiant_id)
            return StudentType(id=item.id, matricule=item.matricule, nom=item.nom,
                               prenom=item.prenom, email=item.email, classe=item.classe)

    @strawberry.field
    def subject(self) -> SubjectType:
        with SessionLocal() as db:
            item = SubjectService(db).get(self.matiere_id)
            return SubjectType(id=item.id, code=item.code, nom=item.nom, description=item.description,
                               coefficient=item.coefficient, credits=item.credits)

    @classmethod
    def from_model(cls, item):
        return cls(id=item.id, etudiant_id=item.etudiant_id, matiere_id=item.matiere_id,
                   note=item.note, session=item.session, annee_universitaire=item.annee_universitaire)


@strawberry.type
class StudentResultType:
    student: StudentType
    average: float | None
    weighted_average: float | None
    credits: int
    validated_subjects: list[SubjectType]
    validated: bool


def student_type(item):
    return StudentType(id=item.id, matricule=item.matricule, nom=item.nom, prenom=item.prenom,
                       email=item.email, classe=item.classe)


@strawberry.type
class Query:
    @strawberry.field
    def students(self, search: str | None = None) -> list[StudentType]:
        with SessionLocal() as db:
            return [student_type(x) for x in StudentService(db).list(search)]

    @strawberry.field
    def student(self, id: int) -> StudentType | None:
        with SessionLocal() as db:
            item = StudentService(db).get(id)
            return student_type(item)

    @strawberry.field
    def subjects(self) -> list[SubjectType]:
        with SessionLocal() as db:
            return [SubjectType(id=x.id, code=x.code, nom=x.nom, description=x.description,
                                coefficient=x.coefficient, credits=x.credits)
                    for x in SubjectService(db).list()]

    @strawberry.field
    def grades(self) -> list[GradeType]:
        with SessionLocal() as db:
            return [GradeType.from_model(x) for x in GradeService(db).list()]

    @strawberry.field
    def student_result(self, id: int) -> StudentResultType:
        with SessionLocal() as db:
            r = ResultService(db).student_result(id)
            return StudentResultType(
                student=student_type(r["student"]),
                average=r["average"],
                weighted_average=r["weighted_average"],
                credits=r["credits"],
                validated_subjects=[SubjectType(id=x.id, code=x.code, nom=x.nom,
                                                description=x.description, coefficient=x.coefficient,
                                                credits=x.credits) for x in r["validated_subjects"]],
                validated=r["validated"],
            )


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_student(self, matricule: str, nom: str, prenom: str, email: str,
                       classe: str = "Informatique") -> StudentType:
        with SessionLocal() as db:
            data = StudentCreate(matricule=matricule, nom=nom, prenom=prenom,
                                 email=email, classe=classe)
            return student_type(StudentService(db).create(data))

    @strawberry.mutation
    def create_subject(self, code: str, nom: str, coefficient: float, credits: int,
                       description: str = "") -> SubjectType:
        with SessionLocal() as db:
            data = SubjectCreate(code=code, nom=nom, description=description,
                                 coefficient=coefficient, credits=credits)
            item = SubjectService(db).create(data)
            return SubjectType(id=item.id, code=item.code, nom=item.nom, description=item.description,
                               coefficient=item.coefficient, credits=item.credits)

    @strawberry.mutation
    def create_grade(self, etudiant_id: int, matiere_id: int, note: float,
                     session: str, annee_universitaire: str) -> GradeType:
        with SessionLocal() as db:
            data = GradeCreate(etudiant_id=etudiant_id, matiere_id=matiere_id, note=note,
                               session=session, annee_universitaire=annee_universitaire)
            return GradeType.from_model(GradeService(db).create(data))


schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_router = GraphQLRouter(schema)
