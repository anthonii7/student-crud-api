from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentPatch, StudentResponse, StudentUpdate

router = APIRouter(prefix="/students", tags=["students"])


def get_student_or_404(db: Session, student_id: int) -> Student:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


def save_student(db: Session, student: Student) -> Student:
    """commit, or 409 if the email is already taken (email is unique)"""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    db.refresh(student)
    return student


# CREATE
@router.post("", response_model=StudentResponse, status_code=201)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    db_student = Student(**student.model_dump())
    db.add(db_student)
    return save_student(db, db_student)


# READ (many)
@router.get("", response_model=list[StudentResponse])
def list_students(
    major: Optional[str] = None,
    min_gpa: Optional[float] = Query(default=None, ge=0.0, le=4.0),
    db: Session = Depends(get_db),
):
    query = db.query(Student)
    if major:
        query = query.filter(Student.major.ilike(major))  # not case sensitive
    if min_gpa is not None:
        query = query.filter(Student.gpa >= min_gpa)
    return query.all()


# READ (one)
@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return get_student_or_404(db, student_id)


# UPDATE (full)
@router.put("/{student_id}", response_model=StudentResponse)
def replace_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db)):
    db_student = get_student_or_404(db, student_id)
    # every field gets replaced - leaving out major/gpa sets them back to None
    for field, value in data.model_dump().items():
        setattr(db_student, field, value)
    return save_student(db, db_student)


# UPDATE (partial)
@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, data: StudentPatch, db: Session = Depends(get_db)):
    db_student = get_student_or_404(db, student_id)
    # only the fields the client actually sent
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(db_student, field, value)
    return save_student(db, db_student)


# DELETE
@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db_student = get_student_or_404(db, student_id)
    db.delete(db_student)
    db.commit()
    return {"message": f"Student {student_id} deleted"}
