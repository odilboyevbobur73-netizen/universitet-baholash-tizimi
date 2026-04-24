from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    username: str
    full_name: str
    role: str
    email: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class StudentBase(BaseModel):
    birth_date: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    group_name: Optional[str] = None
    faculty: Optional[str] = None
    direction: Optional[str] = None
    course: Optional[int] = None


class StudentResponse(StudentBase):
    id: int
    user_id: int
    photo: Optional[str] = None
    user: UserResponse

    class Config:
        from_attributes = True


class SubjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    teacher_id: Optional[int] = None


class SubjectCreate(SubjectBase):
    pass


class SubjectResponse(SubjectBase):
    id: int
    teacher: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class GradeCreate(BaseModel):
    student_id: int
    subject_id: int
    grade: int  # 0-100
    comment: Optional[str] = None


class GradeResponse(BaseModel):
    id: int
    student_id: int
    subject_id: int
    teacher_id: int
    grade: int
    comment: Optional[str] = None
    date: Optional[datetime] = None
    subject: Optional[SubjectResponse] = None
    teacher: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: int
    full_name: str


class LoginData(BaseModel):
    username: str
    password: str
