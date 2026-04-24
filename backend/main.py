import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base, SessionLocal
import models
from routers import auth_router, users_router, students_router, subjects_router, grades_router
from auth import get_password_hash

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Universitet Baholash Tizimi", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads/photos", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/ui", StaticFiles(directory=frontend_path, html=True), name="frontend")

app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(students_router.router)
app.include_router(subjects_router.router)
app.include_router(grades_router.router)


def create_default_admin():
    db = SessionLocal()
    try:
        admin = db.query(models.User).filter(models.User.username == "admin").first()
        if not admin:
            admin = models.User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role="admin",
                full_name="Administrator",
                email="admin@school.uz",
            )
            db.add(admin)
            db.commit()
            print("Default admin created: username=admin, password=admin123")
    finally:
        db.close()


@app.on_event("startup")
def startup_event():
    create_default_admin()


@app.get("/")
def root():
    return {"message": "Universitet Baholash Tizimi API"}
