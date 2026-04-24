from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import get_current_user, require_admin
from typing import List, Optional
import os
import uuid
import aiofiles

router = APIRouter(prefix="/students", tags=["students"])

UPLOAD_DIR = "uploads/photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=List[schemas.StudentResponse])
def get_students(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(models.Student).join(models.User).all()


@router.get("/{student_id}", response_model=schemas.StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="O'quvchi topilmadi")
    return student


@router.put("/{student_id}")
async def update_student(
    student_id: int,
    birth_date: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    group_name: Optional[str] = Form(None),
    faculty: Optional[str] = Form(None),
    direction: Optional[str] = Form(None),
    course: Optional[int] = Form(None),
    photo: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Talaba topilmadi")

    if birth_date is not None:
        student.birth_date = birth_date
    if address is not None:
        student.address = address
    if phone is not None:
        student.phone = phone
    if group_name is not None:
        student.group_name = group_name
    if faculty is not None:
        student.faculty = faculty
    if direction is not None:
        student.direction = direction
    if course is not None:
        student.course = course

    if photo and photo.filename:
        ext = photo.filename.split(".")[-1].lower()
        if ext not in ["jpg", "jpeg", "png", "gif", "webp"]:
            raise HTTPException(status_code=400, detail="Faqat rasm fayllari qabul qilinadi")
        filename = f"{uuid.uuid4()}.{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        async with aiofiles.open(filepath, "wb") as f:
            content = await photo.read()
            await f.write(content)
        if student.photo:
            old_path = os.path.join(UPLOAD_DIR, student.photo)
            if os.path.exists(old_path):
                os.remove(old_path)
        student.photo = filename

    db.commit()
    return {"message": "Ma'lumotlar yangilandi"}


@router.get("/{student_id}/grades")
def get_student_grades(student_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Talaba topilmadi")

    grades = db.query(models.Grade).filter(models.Grade.student_id == student_id).all()
    result = []
    for g in grades:
        result.append({
            "id": g.id,
            "grade": g.grade,
            "comment": g.comment,
            "date": g.date.isoformat() if g.date else None,
            "subject": {"id": g.subject.id, "name": g.subject.name} if g.subject else None,
            "teacher": {"id": g.teacher.id, "full_name": g.teacher.full_name} if g.teacher else None,
        })
    return result
