import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.database import get_db
from app.config import settings
from app.models.user import User
from app.models.quiz import PDFDocument, Reviewer, Quiz, Question
from app.models.result import QuizAttempt
from app.schemas.student import GenerateQuizRequest, SubmitQuizRequest
from app.services.auth_service import get_current_user
from app.services.pdf_service import extract_text_from_pdf
from app.services.reviewer import ReviewerService
from app.services.quiz_engine import QuizEngine

router = APIRouter(prefix="/api/student", tags=["student"])
reviewer_svc = ReviewerService()
quiz_engine = QuizEngine()


@router.post("/upload-pdf")
def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    text = extract_text_from_pdf(file_path)
    pdf_doc = PDFDocument(
        filename=file.filename, extracted_text=text, uploaded_by=current_user.id
    )
    db.add(pdf_doc)
    db.commit()
    db.refresh(pdf_doc)
    review = reviewer_svc.generate(text)
    reviewer = Reviewer(
        pdf_id=pdf_doc.id,
        overview=review["overview"],
        key_terminologies=review["key_terminologies"],
        main_study_points=review["main_study_points"],
    )
    db.add(reviewer)
    db.commit()
    return {"pdf_id": pdf_doc.id, "reviewer": review}


@router.get("/reviewer/{pdf_id}")
def get_reviewer(
    pdf_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reviewer = db.query(Reviewer).filter(Reviewer.pdf_id == pdf_id).first()
    if not reviewer:
        raise HTTPException(status_code=404, detail="Reviewer not found")
    return {
        "overview": reviewer.overview,
        "key_terminologies": reviewer.key_terminologies,
        "main_study_points": reviewer.main_study_points,
    }


@router.post("/generate-quiz")
def generate_quiz(
    req: GenerateQuizRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pdf = db.query(PDFDocument).filter(PDFDocument.id == req.pdf_id).first()
    if not pdf:
        raise HTTPException(status_code=404, detail="PDF not found")
    questions_data = quiz_engine.generate(
        pdf.extracted_text, req.difficulty, req.quiz_type
    )
    quiz = Quiz(
        pdf_id=pdf.id,
        created_by=current_user.id,
        difficulty=req.difficulty,
        quiz_type=req.quiz_type,
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    db_questions = []
    for i, q in enumerate(questions_data):
        dbq = Question(
            quiz_id=quiz.id,
            question_text=q["question_text"],
            correct_answer=q["correct_answer"],
            options=q.get("options"),
            order=i + 1,
        )
        db.add(dbq)
        db_questions.append(dbq)
    db.commit()
    for q in db_questions:
        db.refresh(q)
    return {
        "quiz_id": quiz.id,
        "questions": [
            {
                "id": q.id,
                "question_text": q.question_text,
                "options": q.options,
                "order": q.order,
            }
            for q in db_questions
        ],
    }


@router.post("/submit-quiz")
def submit_quiz(
    req: SubmitQuizRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    quiz = db.query(Quiz).filter(Quiz.id == req.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    questions = db.query(Question).filter(Question.quiz_id == quiz.id).all()
    score = 0
    details = []
    for q in questions:
        student_answer = req.answers.get(str(q.id), "")
        is_correct = student_answer.strip().lower() == q.correct_answer.strip().lower()
        if is_correct:
            score += 1
        details.append(
            {
                "question_id": q.id,
                "correct": is_correct,
                "correct_answer": q.correct_answer,
                "your_answer": student_answer,
            }
        )
    attempt = QuizAttempt(
        quiz_id=quiz.id,
        student_id=current_user.id,
        score=score,
        total_questions=len(questions),
        answers=req.answers,
        started_at=datetime.now(timezone.utc),
    )
    db.add(attempt)
    db.commit()
    return {"score": score, "total": len(questions), "details": details}


@router.get("/results")
def get_results(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    attempts = (
        db.query(QuizAttempt)
        .filter(QuizAttempt.student_id == current_user.id)
        .all()
    )
    return [
        {
            "quiz_id": a.quiz_id,
            "score": a.score,
            "total": a.total_questions,
            "submitted_at": str(a.submitted_at),
        }
        for a in attempts
    ]
