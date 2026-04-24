from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import get_current_user, require_admin
from typing import List

router = APIRouter(prefix="/subjects", tags=["subjects"])


@router.get("/", response_model=List[schemas.SubjectResponse])
def get_subjects(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(models.Subject).all()


@router.post("/", response_model=schemas.SubjectResponse)
def create_subject(subject_data: schemas.SubjectCreate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    existing = db.query(models.Subject).filter(models.Subject.name == subject_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bu fan allaqachon mavjud")

    subject = models.Subject(**subject_data.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@router.put("/{subject_id}", response_model=schemas.SubjectResponse)
def update_subject(subject_id: int, subject_data: schemas.SubjectCreate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    subject = db.query(models.Subject).filter(models.Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Fan topilmadi")

    for key, value in subject_data.model_dump(exclude_unset=True).items():
        setattr(subject, key, value)
    db.commit()
    db.refresh(subject)
    return subject


@router.delete("/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    subject = db.query(models.Subject).filter(models.Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Fan topilmadi")

    for grade in subject.grades:
        db.delete(grade)

    db.delete(subject)
    db.commit()
    return {"message": "Fan o'chirildi"}
