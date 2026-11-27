from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.schemas import *
from app.services.services import StudentService, SubjectService, GradeService, ResultService

router = APIRouter(prefix="/api")


@router.get("/students", response_model=list[StudentOut])
def list_students(search: str = None, db: Session = Depends(get_db)):
    return StudentService(db).list(search)


@router.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return StudentService(db).get(student_id)


@router.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
    return StudentService(db).create(data)


@router.put("/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db)):
    return StudentService(db).update(student_id, data)


@router.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    StudentService(db).delete(student_id)


@router.get("/subjects", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db)):
    return SubjectService(db).list()


@router.get("/subjects/{subject_id}", response_model=SubjectOut)
def get_subject(subject_id: int, db: Session = Depends(get_db)):
    return SubjectService(db).get(subject_id)


@router.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
    return SubjectService(db).create(data)


@router.put("/subjects/{subject_id}", response_model=SubjectOut)
def update_subject(subject_id: int, data: SubjectUpdate, db: Session = Depends(get_db)):
    return SubjectService(db).update(subject_id, data)


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    SubjectService(db).delete(subject_id)


@router.get("/grades", response_model=list[GradeOut])
def list_grades(db: Session = Depends(get_db)):
    return GradeService(db).list()


@router.post("/grades", response_model=GradeOut, status_code=status.HTTP_201_CREATED)
def create_grade(data: GradeCreate, db: Session = Depends(get_db)):
    return GradeService(db).create(data)


@router.put("/grades/{grade_id}", response_model=GradeOut)
def update_grade(grade_id: int, data: GradeUpdate, db: Session = Depends(get_db)):
    return GradeService(db).update(grade_id, data)


@router.delete("/grades/{grade_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    GradeService(db).delete(grade_id)


@router.get("/students/{student_id}/grades", response_model=list[GradeOut])
def student_grades(student_id: int, db: Session = Depends(get_db)):
    return GradeService(db).student_grades(student_id)


@router.get("/subjects/{subject_id}/grades", response_model=list[GradeOut])
def subject_grades(subject_id: int, db: Session = Depends(get_db)):
    return GradeService(db).subject_grades(subject_id)


@router.get("/students/{student_id}/average")
def student_average(student_id: int, db: Session = Depends(get_db)):
    result = ResultService(db).student_result(student_id)
    return {"average": result["average"], "weighted_average": result["weighted_average"]}


@router.get("/students/{student_id}/results")
def student_results(student_id: int, db: Session = Depends(get_db)):
    result = ResultService(db).student_result(student_id)
    return {
        "student": StudentOut.model_validate(result["student"]),
        "average": result["average"],
        "weighted_average": result["weighted_average"],
        "credits": result["credits"],
        "validated_subjects": [SubjectOut.model_validate(x) for x in result["validated_subjects"]],
        "validated": result["validated"],
    }
