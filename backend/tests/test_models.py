from app.models.user import User
from app.models.classroom import Classroom, ClassroomMember
from app.models.quiz import PDFDocument, Reviewer, Quiz, Question
from app.models.result import QuizAttempt


def test_create_user(db):
    user = User(email="test@test.com", username="testuser", hashed_password="hash", role="student")
    db.add(user)
    db.commit()
    assert user.id is not None
    assert user.role == "student"


def test_create_classroom(db):
    teacher = User(email="t@t.com", username="teacher1", hashed_password="hash", role="teacher")
    db.add(teacher)
    db.commit()
    classroom = Classroom(name="History 101", access_code="ABC123", teacher_id=teacher.id)
    db.add(classroom)
    db.commit()
    assert classroom.id is not None
    assert classroom.access_code == "ABC123"


def test_create_quiz_with_questions(db):
    user = User(email="u@u.com", username="user1", hashed_password="hash", role="student")
    db.add(user)
    db.commit()
    pdf = PDFDocument(filename="test.pdf", extracted_text="Some text", uploaded_by=user.id)
    db.add(pdf)
    db.commit()
    quiz = Quiz(pdf_id=pdf.id, created_by=user.id, difficulty="easy", quiz_type="multiple_choice")
    db.add(quiz)
    db.commit()
    q = Question(quiz_id=quiz.id, question_text="What is X?", correct_answer="Y", options=["Y", "A", "B", "C"], order=1)
    db.add(q)
    db.commit()
    assert quiz.id is not None
    assert q.quiz_id == quiz.id
