import random, string, os, shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.models.user import User
from app.models.classroom import Classroom, ClassroomMember
from app.models.quiz import PDFDocument, Quiz, Question
from app.models.result import QuizAttempt
from app.schemas.teacher import CreateClassroomRequest, JoinClassroomRequest, CreateClassroomQuizRequest
from app.services.auth_service import get_current_user
from app.services.pdf_service import extract_text_from_pdf
from app.services.quiz_engine import QuizEngine
from app.services.pdf_validator import PDFValidator

router = APIRouter(tags=["teacher"])
quiz_engine = QuizEngine()
pdf_validator = PDFValidator()

def _generate_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

@router.get("/api/teacher/classrooms")
def list_classrooms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    classrooms = db.query(Classroom).filter(Classroom.teacher_id == current_user.id).order_by(Classroom.created_at.desc()).all()
    return [{"id": c.id, "name": c.name, "access_code": c.access_code} for c in classrooms]

@router.post("/api/teacher/classroom", status_code=201)
def create_classroom(req: CreateClassroomRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can create classrooms")
    code = _generate_code()
    while db.query(Classroom).filter(Classroom.access_code == code).first():
        code = _generate_code()
    classroom = Classroom(name=req.name, access_code=code, teacher_id=current_user.id)
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return {"id": classroom.id, "name": classroom.name, "access_code": classroom.access_code}

@router.get("/api/teacher/classroom/{classroom_id}")
def get_classroom(classroom_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    members = db.query(ClassroomMember).filter(ClassroomMember.classroom_id == classroom_id).all()
    students = []
    for m in members:
        user = db.query(User).filter(User.id == m.student_id).first()
        if user:
            students.append({"id": user.id, "username": user.username, "email": user.email})
    return {"id": classroom.id, "name": classroom.name, "access_code": classroom.access_code, "students": students}

@router.post("/api/classroom/join")
def join_classroom(req: JoinClassroomRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    classroom = db.query(Classroom).filter(Classroom.access_code == req.access_code).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Invalid access code")
    existing = db.query(ClassroomMember).filter(
        ClassroomMember.classroom_id == classroom.id, ClassroomMember.student_id == current_user.id
    ).first()
    if existing:
        return {"message": "Already joined", "classroom_id": classroom.id, "classroom_name": classroom.name}
    member = ClassroomMember(classroom_id=classroom.id, student_id=current_user.id)
    db.add(member)
    db.commit()
    return {"message": "Joined successfully", "classroom_id": classroom.id, "classroom_name": classroom.name}

@router.get("/api/student/classrooms")
def list_student_classrooms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = db.query(ClassroomMember).filter(ClassroomMember.student_id == current_user.id).all()
    result = []
    for m in memberships:
        classroom = db.query(Classroom).filter(Classroom.id == m.classroom_id).first()
        if classroom:
            teacher = db.query(User).filter(User.id == classroom.teacher_id).first()
            result.append({"id": classroom.id, "name": classroom.name, "teacher": teacher.username if teacher else "Unknown"})
    return result

@router.get("/api/student/classroom/{classroom_id}")
def get_student_classroom(classroom_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    member = db.query(ClassroomMember).filter(
        ClassroomMember.classroom_id == classroom_id, ClassroomMember.student_id == current_user.id
    ).first()
    if not member:
        raise HTTPException(status_code=403, detail="Not a member of this classroom")
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    teacher = db.query(User).filter(User.id == classroom.teacher_id).first()
    quizzes = db.query(Quiz).filter(Quiz.classroom_id == classroom_id).order_by(Quiz.created_at.desc()).all()
    return {
        "id": classroom.id,
        "name": classroom.name,
        "teacher": teacher.username if teacher else "Unknown",
        "quizzes": [
            {
                "id": q.id,
                "difficulty": q.difficulty,
                "quiz_type": q.quiz_type,
                "time_limit": q.time_limit_seconds,
                "created_at": str(q.created_at),
            }
            for q in quizzes
        ],
    }

@router.post("/api/teacher/upload-pdf")
def teacher_upload_pdf(classroom_id: int, file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    text = extract_text_from_pdf(file_path)

    # Validate PDF content before saving
    validation = pdf_validator.validate(text, filename=file.filename)
    if not validation["valid"]:
        os.remove(file_path)
        raise HTTPException(status_code=422, detail={
            "message": "PDF content is not suitable for quiz generation",
            "validation_logs": validation["logs"],
        })

    pdf_doc = PDFDocument(filename=file.filename, extracted_text=text, uploaded_by=current_user.id, classroom_id=classroom_id)
    db.add(pdf_doc)
    db.commit()
    db.refresh(pdf_doc)
    return {
        "pdf_id": pdf_doc.id,
        "validation_logs": validation["logs"],
        "content_stats": validation["stats"],
    }

@router.post("/api/teacher/create-quiz")
def teacher_create_quiz(req: CreateClassroomQuizRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can create quizzes")
    pdf = db.query(PDFDocument).filter(PDFDocument.id == req.pdf_id).first()
    if not pdf:
        raise HTTPException(status_code=404, detail="PDF not found")
    questions_data = quiz_engine.generate(pdf.extracted_text, req.difficulty, req.quiz_type)
    import logging
    logging.getLogger(__name__).info(
        "Quiz generated: pdf_id=%s, difficulty=%s, type=%s, questions=%d",
        req.pdf_id, req.difficulty, req.quiz_type, len(questions_data),
    )
    quiz = Quiz(
        pdf_id=pdf.id, created_by=current_user.id, classroom_id=req.classroom_id,
        difficulty=req.difficulty, quiz_type=req.quiz_type,
        time_limit_seconds=req.time_limit,
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    for i, q in enumerate(questions_data):
        db.add(Question(
            quiz_id=quiz.id, question_text=q["question_text"],
            correct_answer=q["correct_answer"], options=q.get("options"), order=i + 1,
        ))
    db.commit()
    return {"quiz_id": quiz.id, "question_count": len(questions_data)}

@router.get("/api/teacher/quiz/{quiz_id}/results")
def get_quiz_results(quiz_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    attempts = db.query(QuizAttempt).filter(QuizAttempt.quiz_id == quiz_id).all()
    results = []
    for a in attempts:
        user = db.query(User).filter(User.id == a.student_id).first()
        results.append({
            "student": user.username if user else "Unknown",
            "score": a.score, "total": a.total_questions,
            "submitted_at": str(a.submitted_at),
        })
    return results

@router.get("/api/classroom/{classroom_id}/quiz")
def get_classroom_quiz(classroom_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.classroom_id == classroom_id).order_by(Quiz.created_at.desc()).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="No quiz found")
    questions = db.query(Question).filter(Question.quiz_id == quiz.id).order_by(Question.order).all()
    return {
        "quiz_id": quiz.id,
        "difficulty": quiz.difficulty,
        "quiz_type": quiz.quiz_type,
        "time_limit": quiz.time_limit_seconds,
        "questions": [{"id": q.id, "question_text": q.question_text, "options": q.options, "order": q.order} for q in questions],
    }
