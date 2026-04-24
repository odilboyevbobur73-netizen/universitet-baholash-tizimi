from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import get_current_user, require_admin_or_teacher
from typing import List

router = APIRouter(prefix="/grades", tags=["grades"])


@router.post("/", response_model=schemas.GradeResponse)
def add_grade(grade_data: schemas.GradeCreate, db: Session = Depends(get_db), current_user=Depends(require_admin_or_teacher)):
    if grade_data.grade < 0 or grade_data.grade > 100:
        raise HTTPException(status_code=400, detail="Baho 0 dan 100 gacha bo'lishi kerak")

    student = db.query(models.Student).filter(models.Student.id == grade_data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="O'quvchi topilmadi")

    subject = db.query(models.Subject).filter(models.Subject.id == grade_data.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Fan topilmadi")

    grade = models.Grade(
        student_id=grade_data.student_id,
        subject_id=grade_data.subject_id,
        teacher_id=current_user.id,
        grade=grade_data.grade,
        comment=grade_data.comment,
    )
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade


@router.get("/all")
def get_all_grades(db: Session = Depends(get_db), current_user=Depends(require_admin_or_teacher)):
    grades = db.query(models.Grade).all()
    result = []
    for g in grades:
        result.append({
            "id": g.id,
            "grade": g.grade,
            "comment": g.comment,
            "date": g.date.isoformat() if g.date else None,
            "student": {
                "id": g.student.id,
                "full_name": g.student.user.full_name if g.student and g.student.user else "",
            } if g.student else None,
            "subject": {"id": g.subject.id, "name": g.subject.name} if g.subject else None,
            "teacher": {"id": g.teacher.id, "full_name": g.teacher.full_name} if g.teacher else None,
        })
    return result


@router.delete("/{grade_id}")
def delete_grade(grade_id: int, db: Session = Depends(get_db), current_user=Depends(require_admin_or_teacher)):
    grade = db.query(models.Grade).filter(models.Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Baho topilmadi")

    if current_user.role == "teacher" and grade.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu bahoni o'chira olmaysiz")

    db.delete(grade)
    db.commit()
    return {"message": "Baho o'chirildi"}
