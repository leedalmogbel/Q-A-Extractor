from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.models import User, Classroom, Quiz, PDFDocument, QuizAttempt
from app.routers import auth, students, teachers

app = FastAPI(title="Quiz Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(teachers.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
