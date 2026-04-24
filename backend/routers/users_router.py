from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import get_password_hash, require_admin, get_current_user
from typing import List

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "email": current_user.email,
    }


@router.get("/", response_model=List[schemas.UserResponse])
def get_users(db: Session = Depends(get_db), current_user=Depends(require_admin)):
    return db.query(models.User).all()


@router.get("/teachers", response_model=List[schemas.UserResponse])
def get_teachers(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(models.User).filter(models.User.role == "teacher").all()


@router.post("/", response_model=schemas.UserResponse)
def create_user(user_data: schemas.UserCreate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    existing = db.query(models.User).filter(models.User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bu username allaqachon mavjud")

    user = models.User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        role=user_data.role,
        full_name=user_data.full_name,
        email=user_data.email,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if user_data.role == "student":
        student = models.Student(user_id=user.id)
        db.add(student)
        db.commit()

    return user


@router.put("/{user_id}", response_model=schemas.UserResponse)
def update_user(user_id: int, user_data: schemas.UserCreate, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    user.full_name = user_data.full_name
    user.email = user_data.email
    user.role = user_data.role
    if user_data.password:
        user.password_hash = get_password_hash(user_data.password)

    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(require_admin)):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="O'zingizni o'chira olmaysiz")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if user.student_profile:
        for grade in user.student_profile.grades:
            db.delete(grade)
        db.delete(user.student_profile)

    db.delete(user)
    db.commit()
    return {"message": "O'chirildi"}
