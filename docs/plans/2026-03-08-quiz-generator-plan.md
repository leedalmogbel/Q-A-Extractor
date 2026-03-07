# Quiz Generator Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a web app that generates quizzes from uploaded PDFs using rule-based NLP, with Student and Teacher roles.

**Architecture:** FastAPI backend + React frontend in a monorepo. SQLite via SQLAlchemy. JWT auth. spaCy + TF-IDF for NLP. No AI/LLM.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, spaCy, scikit-learn, PyMuPDF, React, Vite

---

## Task 1: Backend Project Scaffolding

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/requirements.txt`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`

**Step 1: Create requirements.txt**

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy==2.0.35
pydantic[email]==2.9.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.12
PyMuPDF==1.24.0
spacy==3.7.6
scikit-learn==1.5.0
nltk==3.9.1
pytest==8.3.0
httpx==0.27.0
```

**Step 2: Create config.py**

```python
from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./quiz_generator.db"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    UPLOAD_DIR: str = "uploads"

settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
```

**Step 3: Create database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Step 4: Create main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base

app = FastAPI(title="Quiz Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

@app.get("/api/health")
def health():
    return {"status": "ok"}
```

**Step 5: Create conftest.py**

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client(db):
    def override_get_db():
        yield db
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

**Step 6: Install deps and verify**

```bash
cd backend && pip install -r requirements.txt
python -m spacy download en_core_web_sm
pytest tests/ -v
```

**Step 7: Commit**

```bash
git add backend/
git commit -m "feat: scaffold backend with FastAPI, SQLAlchemy, test config"
```

---

## Task 2: Database Models

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/classroom.py`
- Create: `backend/app/models/quiz.py`
- Create: `backend/app/models/result.py`
- Create: `backend/tests/test_models.py`

**Step 1: Write failing test**

```python
# backend/tests/test_models.py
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
    q = Question(quiz_id=quiz.id, question_text="What is X?", correct_answer="Y", options='["Y","A","B","C"]', order=1)
    db.add(q)
    db.commit()
    assert quiz.id is not None
    assert q.quiz_id == quiz.id
```

**Step 2: Run test to verify it fails**

```bash
pytest backend/tests/test_models.py -v
```
Expected: FAIL (imports don't exist)

**Step 3: Implement models**

```python
# backend/app/models/user.py
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "student" or "teacher"
    created_at = Column(DateTime, server_default=func.now())
```

```python
# backend/app/models/classroom.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class Classroom(Base):
    __tablename__ = "classrooms"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    access_code = Column(String(6), unique=True, nullable=False, index=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class ClassroomMember(Base):
    __tablename__ = "classroom_members"
    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    joined_at = Column(DateTime, server_default=func.now())
```

```python
# backend/app/models/quiz.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base

class PDFDocument(Base):
    __tablename__ = "pdf_documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class Reviewer(Base):
    __tablename__ = "reviewers"
    id = Column(Integer, primary_key=True, index=True)
    pdf_id = Column(Integer, ForeignKey("pdf_documents.id"), nullable=False)
    overview = Column(Text, nullable=False)
    key_terminologies = Column(JSON, nullable=False)
    main_study_points = Column(JSON, nullable=False)

class Quiz(Base):
    __tablename__ = "quizzes"
    id = Column(Integer, primary_key=True, index=True)
    pdf_id = Column(Integer, ForeignKey("pdf_documents.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=True)
    difficulty = Column(String, nullable=False)
    quiz_type = Column(String, nullable=False)
    time_limit_seconds = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    question_text = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)
    options = Column(JSON, nullable=True)
    order = Column(Integer, nullable=False)
```

```python
# backend/app/models/result.py
from sqlalchemy import Column, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    answers = Column(JSON, nullable=False)
    started_at = Column(DateTime, nullable=False)
    submitted_at = Column(DateTime, server_default=func.now())
```

```python
# backend/app/models/__init__.py
from app.models.user import User
from app.models.classroom import Classroom, ClassroomMember
from app.models.quiz import PDFDocument, Reviewer, Quiz, Question
from app.models.result import QuizAttempt
```

Update `main.py` to import models so tables are created:
```python
# Add to top of main.py after existing imports
from app.models import User, Classroom, Quiz, PDFDocument, QuizAttempt
```

**Step 4: Run tests**

```bash
pytest backend/tests/test_models.py -v
```
Expected: PASS

**Step 5: Commit**

```bash
git add backend/app/models/ backend/tests/test_models.py
git commit -m "feat: add all database models"
```

---

## Task 3: Auth System (Schemas + JWT Utilities)

**Files:**
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/schemas/auth.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/auth_service.py`
- Create: `backend/tests/test_auth.py`

**Step 1: Write failing test**

```python
# backend/tests/test_auth.py
def test_register_student(client):
    resp = client.post("/api/auth/register", json={
        "email": "student@test.com",
        "username": "student1",
        "password": "password123",
        "role": "student"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "student@test.com"
    assert data["role"] == "student"
    assert "id" in data

def test_register_duplicate_email(client):
    client.post("/api/auth/register", json={
        "email": "dup@test.com", "username": "user1", "password": "pass123", "role": "student"
    })
    resp = client.post("/api/auth/register", json={
        "email": "dup@test.com", "username": "user2", "password": "pass123", "role": "student"
    })
    assert resp.status_code == 400

def test_login_success(client):
    client.post("/api/auth/register", json={
        "email": "login@test.com", "username": "loginuser", "password": "pass123", "role": "teacher"
    })
    resp = client.post("/api/auth/login", json={
        "email": "login@test.com", "password": "pass123"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()

def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
        "email": "wrong@test.com", "username": "wronguser", "password": "pass123", "role": "student"
    })
    resp = client.post("/api/auth/login", json={
        "email": "wrong@test.com", "password": "wrongpass"
    })
    assert resp.status_code == 401

def test_get_me(client):
    client.post("/api/auth/register", json={
        "email": "me@test.com", "username": "meuser", "password": "pass123", "role": "student"
    })
    login_resp = client.post("/api/auth/login", json={
        "email": "me@test.com", "password": "pass123"
    })
    token = login_resp.json()["access_token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "me@test.com"
```

**Step 2: Run test to verify it fails**

```bash
pytest backend/tests/test_auth.py -v
```

**Step 3: Implement schemas**

```python
# backend/app/schemas/auth.py
from pydantic import BaseModel, EmailStr

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    role: str  # "student" or "teacher"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    role: str

    class Config:
        from_attributes = True
```

**Step 4: Implement auth service**

```python
# backend/app/services/auth_service.py
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
```

**Step 5: Implement auth router**

```python
# backend/app/routers/__init__.py
```

```python
# backend/app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.services.auth_service import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if req.role not in ("student", "teacher"):
        raise HTTPException(status_code=400, detail="Role must be 'student' or 'teacher'")
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    user = User(
        email=req.email,
        username=req.username,
        hashed_password=hash_password(req.password),
        role=req.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(user.id)
    return TokenResponse(access_token=token)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
```

Register router in `main.py` — add:
```python
from app.routers import auth
app.include_router(auth.router)
```

**Step 6: Run tests**

```bash
pytest backend/tests/test_auth.py -v
```
Expected: PASS

**Step 7: Commit**

```bash
git add backend/app/schemas/ backend/app/services/ backend/app/routers/ backend/tests/test_auth.py
git commit -m "feat: add auth system with register, login, JWT"
```

---

## Task 4: PDF Extraction Service

**Files:**
- Create: `backend/app/services/pdf_service.py`
- Create: `backend/tests/test_pdf_service.py`
- Create: `backend/tests/fixtures/sample.pdf` (generate in test setup)

**Step 1: Write failing test**

```python
# backend/tests/test_pdf_service.py
import fitz
import os
import tempfile
from app.services.pdf_service import extract_text_from_pdf

def _create_sample_pdf(text: str) -> str:
    path = os.path.join(tempfile.gettempdir(), "test_sample.pdf")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text, fontsize=12)
    doc.save(path)
    doc.close()
    return path

def test_extract_text():
    path = _create_sample_pdf("The French Revolution began in 1789. It was a period of radical political change.")
    text = extract_text_from_pdf(path)
    assert "French Revolution" in text
    assert "1789" in text
    os.unlink(path)

def test_extract_empty_pdf():
    path = _create_sample_pdf("")
    text = extract_text_from_pdf(path)
    assert text.strip() == ""
    os.unlink(path)
```

**Step 2: Run test — expect FAIL**

```bash
pytest backend/tests/test_pdf_service.py -v
```

**Step 3: Implement**

```python
# backend/app/services/pdf_service.py
import fitz

def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    return "\n".join(text_parts)
```

**Step 4: Run test — expect PASS**

```bash
pytest backend/tests/test_pdf_service.py -v
```

**Step 5: Commit**

```bash
git add backend/app/services/pdf_service.py backend/tests/test_pdf_service.py
git commit -m "feat: add PDF text extraction service"
```

---

## Task 5: NLP Service (spaCy + TF-IDF)

**Files:**
- Create: `backend/app/services/nlp_service.py`
- Create: `backend/tests/test_nlp_service.py`

**Step 1: Write failing test**

```python
# backend/tests/test_nlp_service.py
from app.services.nlp_service import NLPService

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France.
It began with the Estates General of 1789 and ended with the formation of the French Consulate in November 1799.
The Revolution is defined as the overthrow of the monarchy and the establishment of a republic.
Napoleon Bonaparte rose to prominence during the later stages of the Revolution.
The Declaration of the Rights of Man and of the Citizen was adopted on 26 August 1789.
Democracy refers to a system of government where citizens exercise power by voting.
The Bastille was a fortress in Paris known as the Bastille Saint-Antoine.
"""

def test_get_sentences():
    nlp = NLPService()
    sentences = nlp.get_sentences(SAMPLE_TEXT)
    assert len(sentences) >= 5

def test_get_entities():
    nlp = NLPService()
    entities = nlp.get_entities(SAMPLE_TEXT)
    labels = [e["label"] for e in entities]
    # Should find at least some named entities
    assert len(entities) > 0

def test_get_keywords():
    nlp = NLPService()
    keywords = nlp.get_keywords(SAMPLE_TEXT, top_n=5)
    assert len(keywords) == 5
    assert all(isinstance(k, str) for k in keywords)

def test_get_noun_chunks():
    nlp = NLPService()
    chunks = nlp.get_noun_chunks(SAMPLE_TEXT)
    assert len(chunks) > 0

def test_find_definition_sentences():
    nlp = NLPService()
    defs = nlp.find_definition_sentences(SAMPLE_TEXT)
    # Should find "is defined as" and "refers to" patterns
    assert len(defs) >= 1
```

**Step 2: Run test — expect FAIL**

```bash
pytest backend/tests/test_nlp_service.py -v
```

**Step 3: Implement**

```python
# backend/app/services/nlp_service.py
import re
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer

class NLPService:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def get_sentences(self, text: str) -> list[str]:
        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    def get_entities(self, text: str) -> list[dict]:
        doc = self.nlp(text)
        seen = set()
        entities = []
        for ent in doc.ents:
            key = (ent.text, ent.label_)
            if key not in seen:
                seen.add(key)
                entities.append({"text": ent.text, "label": ent.label_})
        return entities

    def get_noun_chunks(self, text: str) -> list[str]:
        doc = self.nlp(text)
        seen = set()
        chunks = []
        for chunk in doc.noun_chunks:
            cleaned = chunk.text.strip()
            if len(cleaned) > 2 and cleaned.lower() not in seen:
                seen.add(cleaned.lower())
                chunks.append(cleaned)
        return chunks

    def get_keywords(self, text: str, top_n: int = 10) -> list[str]:
        sentences = self.get_sentences(text)
        if not sentences:
            return []
        vectorizer = TfidfVectorizer(stop_words="english", max_features=top_n)
        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()
        scores = tfidf_matrix.sum(axis=0).A1
        ranked = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
        return [word for word, score in ranked[:top_n]]

    def find_definition_sentences(self, text: str) -> list[dict]:
        sentences = self.get_sentences(text)
        patterns = [
            r"(.+?)\s+is defined as\s+(.+)",
            r"(.+?)\s+refers to\s+(.+)",
            r"(.+?)\s+is a\s+(.+)",
            r"(.+?)\s+is the\s+(.+)",
            r"(.+?)\s+means\s+(.+)",
        ]
        results = []
        for sent in sentences:
            for pattern in patterns:
                match = re.match(pattern, sent, re.IGNORECASE)
                if match:
                    results.append({
                        "sentence": sent,
                        "term": match.group(1).strip(),
                        "definition": match.group(2).strip(),
                    })
                    break
        return results
```

**Step 4: Run test — expect PASS**

```bash
pytest backend/tests/test_nlp_service.py -v
```

**Step 5: Commit**

```bash
git add backend/app/services/nlp_service.py backend/tests/test_nlp_service.py
git commit -m "feat: add NLP service with spaCy, TF-IDF, definition detection"
```

---

## Task 6: Reviewer Generation Service

**Files:**
- Create: `backend/app/services/reviewer.py`
- Create: `backend/tests/test_reviewer.py`

**Step 1: Write failing test**

```python
# backend/tests/test_reviewer.py
from app.services.reviewer import ReviewerService

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France that began with the Estates General of 1789 and ended with the formation of the French Consulate in November 1799.

The causes of the Revolution are complex. Financial crisis gripped the nation. The monarchy faced bankruptcy due to costly wars and extravagant spending. Social inequality was rampant between the three estates.

The Revolution is defined as the overthrow of the Bourbon monarchy and the establishment of a republic based on democratic principles. Liberty refers to the freedom of individuals from oppressive restrictions imposed by authority.

Key events include the Storming of the Bastille on 14 July 1789. The Declaration of the Rights of Man and of the Citizen was adopted. The Reign of Terror saw mass executions. Napoleon Bonaparte eventually seized power in a coup.

The Revolution had lasting impact on modern political thought. It inspired democratic movements worldwide. The concepts of citizenship and inalienable rights were established.
"""

def test_generate_overview():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "overview" in result
    assert len(result["overview"]) > 50

def test_generate_key_terminologies():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "key_terminologies" in result
    assert len(result["key_terminologies"]) >= 1
    assert "term" in result["key_terminologies"][0]

def test_generate_main_study_points():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "main_study_points" in result
    assert len(result["main_study_points"]) >= 1
```

**Step 2: Run test — expect FAIL**

**Step 3: Implement**

```python
# backend/app/services/reviewer.py
from app.services.nlp_service import NLPService

class ReviewerService:
    def __init__(self):
        self.nlp = NLPService()

    def generate(self, text: str) -> dict:
        return {
            "overview": self._generate_overview(text),
            "key_terminologies": self._generate_terminologies(text),
            "main_study_points": self._generate_study_points(text),
        }

    def _generate_overview(self, text: str) -> str:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        sentences = self.nlp.get_sentences(text)
        overview_parts = []
        # First paragraph as intro
        if paragraphs:
            overview_parts.append(paragraphs[0])
        # Topic sentences from remaining paragraphs
        for para in paragraphs[1:]:
            para_sents = self.nlp.get_sentences(para)
            if para_sents:
                overview_parts.append(para_sents[0])
        return " ".join(overview_parts)

    def _generate_terminologies(self, text: str) -> list[dict]:
        # First try definition patterns
        defs = self.nlp.find_definition_sentences(text)
        terms = [{"term": d["term"], "definition": d["definition"]} for d in defs]
        # Fill with top keywords + context if not enough
        if len(terms) < 5:
            keywords = self.nlp.get_keywords(text, top_n=10)
            sentences = self.nlp.get_sentences(text)
            existing_terms = {t["term"].lower() for t in terms}
            for kw in keywords:
                if kw.lower() in existing_terms:
                    continue
                for sent in sentences:
                    if kw.lower() in sent.lower():
                        terms.append({"term": kw, "definition": sent})
                        existing_terms.add(kw.lower())
                        break
                if len(terms) >= 10:
                    break
        return terms

    def _generate_study_points(self, text: str) -> list[str]:
        sentences = self.nlp.get_sentences(text)
        keywords = self.nlp.get_keywords(text, top_n=10)
        entities = self.nlp.get_entities(text)
        entity_texts = {e["text"].lower() for e in entities}
        scored = []
        for sent in sentences:
            score = 0
            sent_lower = sent.lower()
            for kw in keywords:
                if kw in sent_lower:
                    score += 1
            for et in entity_texts:
                if et in sent_lower:
                    score += 1
            if score > 0:
                scored.append((sent, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [s for s, _ in scored[:10]]
```

**Step 4: Run test — expect PASS**

```bash
pytest backend/tests/test_reviewer.py -v
```

**Step 5: Commit**

```bash
git add backend/app/services/reviewer.py backend/tests/test_reviewer.py
git commit -m "feat: add reviewer generation service"
```

---

## Task 7: Quiz Engine (Rule-Based Question Generation)

**Files:**
- Create: `backend/app/services/quiz_engine.py`
- Create: `backend/tests/test_quiz_engine.py`

**Step 1: Write failing test**

```python
# backend/tests/test_quiz_engine.py
from app.services.quiz_engine import QuizEngine

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France that began with the Estates General of 1789.
Napoleon Bonaparte rose to prominence during the later stages of the Revolution.
The Declaration of the Rights of Man and of the Citizen was adopted on 26 August 1789.
The Revolution is defined as the overthrow of the Bourbon monarchy and establishment of a republic.
Democracy refers to a system of government where citizens exercise power by voting.
The Bastille was a fortress in Paris known as the Bastille Saint-Antoine.
The Reign of Terror was a period of violence during the French Revolution.
The National Assembly was formed by representatives of the Third Estate.
Louis XVI was the king of France at the start of the Revolution.
Maximilien Robespierre was a leading figure of the Reign of Terror.
"""

def test_generate_mcq_easy():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3
    for q in questions:
        assert "question_text" in q
        assert "correct_answer" in q
        assert "options" in q
        assert len(q["options"]) == 4
        assert q["correct_answer"] in q["options"]

def test_generate_fill_blank_easy():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="fill_in_blank", count=3)
    assert len(questions) <= 3
    for q in questions:
        assert "_____" in q["question_text"]
        assert "correct_answer" in q
        assert q["options"] is None

def test_generate_mcq_medium():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="medium", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3

def test_generate_mcq_hard():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="hard", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3

def test_question_count_scaling():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="multiple_choice")
    # ~1 per 200 words, text is ~100 words, so at least 1
    assert len(questions) >= 1
```

**Step 2: Run test — expect FAIL**

**Step 3: Implement**

```python
# backend/app/services/quiz_engine.py
import random
from app.services.nlp_service import NLPService

class QuizEngine:
    def __init__(self):
        self.nlp = NLPService()

    def generate(self, text: str, difficulty: str, quiz_type: str, count: int = None) -> list[dict]:
        if count is None:
            word_count = len(text.split())
            count = max(1, min(20, word_count // 200))
        if quiz_type == "multiple_choice":
            return self._generate_mcq(text, difficulty, count)
        else:
            return self._generate_fill_blank(text, difficulty, count)

    def _generate_mcq(self, text: str, difficulty: str, count: int) -> list[dict]:
        sentences = self.nlp.get_sentences(text)
        entities = self.nlp.get_entities(text)
        noun_chunks = self.nlp.get_noun_chunks(text)
        questions = []

        if difficulty == "easy":
            questions = self._mcq_easy(sentences, entities, noun_chunks)
        elif difficulty == "medium":
            questions = self._mcq_medium(sentences, entities, noun_chunks)
        else:
            questions = self._mcq_hard(sentences, entities, noun_chunks)

        random.shuffle(questions)
        return questions[:count]

    def _mcq_easy(self, sentences, entities, noun_chunks) -> list[dict]:
        """Direct fact questions — replace a named entity with Who/What/Where."""
        questions = []
        entity_by_label = {}
        for e in entities:
            entity_by_label.setdefault(e["label"], []).append(e["text"])

        for sent in sentences:
            for entity in entities:
                if entity["text"] in sent and len(entity["text"]) > 2:
                    label = entity["label"]
                    prompt_word = self._label_to_question_word(label)
                    q_text = f"{prompt_word} {sent.replace(entity['text'], '_____')}?"
                    distractors = self._get_distractors(entity["text"], label, entity_by_label, noun_chunks)
                    if len(distractors) >= 3:
                        options = [entity["text"]] + distractors[:3]
                        random.shuffle(options)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": entity["text"],
                            "options": options,
                        })
                        break
        return questions

    def _mcq_medium(self, sentences, entities, noun_chunks) -> list[dict]:
        """Conceptual questions from topic sentences."""
        questions = []
        keywords = self.nlp.get_keywords("\n".join(sentences), top_n=10)

        for sent in sentences:
            for kw in keywords:
                if kw.lower() in sent.lower():
                    q_text = f"Which of the following best describes the concept related to '{kw}'?"
                    distractors = [c for c in noun_chunks if kw.lower() not in c.lower()][:3]
                    if len(distractors) >= 3:
                        correct = sent[:80] + ("..." if len(sent) > 80 else "")
                        options = [correct] + distractors[:3]
                        random.shuffle(options)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": correct,
                            "options": options,
                        })
                        break
        return questions

    def _mcq_hard(self, sentences, entities, noun_chunks) -> list[dict]:
        """Inference questions combining info from multiple sentences."""
        questions = []
        keywords = self.nlp.get_keywords("\n".join(sentences), top_n=5)

        for i, kw in enumerate(keywords):
            related_sents = [s for s in sentences if kw.lower() in s.lower()]
            if len(related_sents) >= 2:
                q_text = f"Based on the text, which statement about '{kw}' is most accurate?"
                correct = related_sents[0][:80] + ("..." if len(related_sents[0]) > 80 else "")
                unrelated = [s for s in sentences if kw.lower() not in s.lower()]
                distractors = [s[:80] + ("..." if len(s) > 80 else "") for s in unrelated[:3]]
                if len(distractors) >= 3:
                    options = [correct] + distractors[:3]
                    random.shuffle(options)
                    questions.append({
                        "question_text": q_text,
                        "correct_answer": correct,
                        "options": options,
                    })
        return questions

    def _generate_fill_blank(self, text: str, difficulty: str, count: int) -> list[dict]:
        sentences = self.nlp.get_sentences(text)
        entities = self.nlp.get_entities(text)
        keywords = self.nlp.get_keywords(text, top_n=15)
        defs = self.nlp.find_definition_sentences(text)
        questions = []

        if difficulty == "easy":
            # Remove key term from definition sentences
            for d in defs:
                q_text = d["sentence"].replace(d["term"], "_____")
                questions.append({
                    "question_text": q_text,
                    "correct_answer": d["term"],
                    "options": None,
                })
        elif difficulty == "medium":
            # Remove noun phrase from explanatory sentences
            for sent in sentences:
                for kw in keywords:
                    if kw.lower() in sent.lower():
                        q_text = sent.replace(kw, "_____", 1)
                        if q_text != sent:
                            questions.append({
                                "question_text": q_text,
                                "correct_answer": kw,
                                "options": None,
                            })
                            break
        else:
            # Remove entity from complex sentences
            for sent in sentences:
                for ent in entities:
                    if ent["text"] in sent and len(sent.split()) > 10:
                        q_text = sent.replace(ent["text"], "_____", 1)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": ent["text"],
                            "options": None,
                        })
                        break

        random.shuffle(questions)
        return questions[:count]

    def _label_to_question_word(self, label: str) -> str:
        mapping = {
            "PERSON": "Who is mentioned in:",
            "GPE": "What place is referenced in:",
            "LOC": "What location is described in:",
            "DATE": "What date appears in:",
            "ORG": "What organization is mentioned in:",
            "EVENT": "What event is described in:",
        }
        return mapping.get(label, "What is referenced in:")

    def _get_distractors(self, correct: str, label: str, entity_by_label: dict, noun_chunks: list) -> list[str]:
        # Same-type entities first
        same_type = [e for e in entity_by_label.get(label, []) if e != correct]
        if len(same_type) >= 3:
            return random.sample(same_type, 3)
        # Fill with noun chunks
        fillers = [c for c in noun_chunks if c != correct and c not in same_type]
        combined = same_type + fillers
        if len(combined) >= 3:
            return random.sample(combined, 3)
        return combined
```

**Step 4: Run test — expect PASS**

```bash
pytest backend/tests/test_quiz_engine.py -v
```

**Step 5: Commit**

```bash
git add backend/app/services/quiz_engine.py backend/tests/test_quiz_engine.py
git commit -m "feat: add rule-based quiz engine with MCQ and fill-in-blank"
```

---

## Task 8: Student API Routes

**Files:**
- Create: `backend/app/schemas/student.py`
- Create: `backend/app/routers/students.py`
- Create: `backend/tests/test_students.py`

**Step 1: Write failing test**

```python
# backend/tests/test_students.py
import fitz, os, tempfile

def _create_pdf(text):
    path = os.path.join(tempfile.gettempdir(), "upload_test.pdf")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text, fontsize=11)
    doc.save(path)
    doc.close()
    return path

def _register_and_login(client, role="student"):
    import random
    r = random.randint(1, 99999)
    client.post("/api/auth/register", json={
        "email": f"u{r}@t.com", "username": f"u{r}", "password": "pass", "role": role
    })
    resp = client.post("/api/auth/login", json={"email": f"u{r}@t.com", "password": "pass"})
    return resp.json()["access_token"]

def test_upload_pdf(client):
    token = _register_and_login(client)
    pdf_path = _create_pdf("The French Revolution began in 1789. It was a radical change.")
    with open(pdf_path, "rb") as f:
        resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert "pdf_id" in data
    assert "reviewer" in data
    os.unlink(pdf_path)

def test_get_reviewer(client):
    token = _register_and_login(client)
    pdf_path = _create_pdf("Democracy refers to government by the people. The Revolution is defined as change.")
    with open(pdf_path, "rb") as f:
        upload_resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    pdf_id = upload_resp.json()["pdf_id"]
    resp = client.get(f"/api/student/reviewer/{pdf_id}", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert "overview" in resp.json()
    os.unlink(pdf_path)

def test_generate_and_submit_quiz(client):
    token = _register_and_login(client)
    text = "The French Revolution began in 1789. Napoleon Bonaparte rose to power. The Bastille was stormed. Louis XVI was king. Robespierre led the Terror. The Republic was established. Democracy refers to rule by people."
    pdf_path = _create_pdf(text)
    with open(pdf_path, "rb") as f:
        upload_resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    pdf_id = upload_resp.json()["pdf_id"]
    resp = client.post("/api/student/generate-quiz", json={
        "pdf_id": pdf_id, "difficulty": "easy", "quiz_type": "multiple_choice"
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert "quiz_id" in resp.json()
    os.unlink(pdf_path)
```

**Step 2: Run test — expect FAIL**

**Step 3: Implement schemas**

```python
# backend/app/schemas/student.py
from pydantic import BaseModel

class GenerateQuizRequest(BaseModel):
    pdf_id: int
    difficulty: str
    quiz_type: str

class SubmitQuizRequest(BaseModel):
    quiz_id: int
    answers: dict  # {question_id: answer_text}

class QuizResponse(BaseModel):
    quiz_id: int
    questions: list[dict]

class ScoreResponse(BaseModel):
    score: int
    total: int
    details: list[dict]
```

**Step 4: Implement router**

```python
# backend/app/routers/students.py
import os, shutil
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
def upload_pdf(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    text = extract_text_from_pdf(file_path)
    pdf_doc = PDFDocument(filename=file.filename, extracted_text=text, uploaded_by=current_user.id)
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
def get_reviewer(pdf_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reviewer = db.query(Reviewer).filter(Reviewer.pdf_id == pdf_id).first()
    if not reviewer:
        raise HTTPException(status_code=404, detail="Reviewer not found")
    return {
        "overview": reviewer.overview,
        "key_terminologies": reviewer.key_terminologies,
        "main_study_points": reviewer.main_study_points,
    }

@router.post("/generate-quiz")
def generate_quiz(req: GenerateQuizRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pdf = db.query(PDFDocument).filter(PDFDocument.id == req.pdf_id).first()
    if not pdf:
        raise HTTPException(status_code=404, detail="PDF not found")
    questions_data = quiz_engine.generate(pdf.extracted_text, req.difficulty, req.quiz_type)
    quiz = Quiz(pdf_id=pdf.id, created_by=current_user.id, difficulty=req.difficulty, quiz_type=req.quiz_type)
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    db_questions = []
    for i, q in enumerate(questions_data):
        dbq = Question(
            quiz_id=quiz.id, question_text=q["question_text"],
            correct_answer=q["correct_answer"], options=q.get("options"), order=i + 1,
        )
        db.add(dbq)
        db_questions.append(dbq)
    db.commit()
    return {
        "quiz_id": quiz.id,
        "questions": [{"id": q.id, "question_text": q.question_text, "options": q.options, "order": q.order} for q in db_questions],
    }

@router.post("/submit-quiz")
def submit_quiz(req: SubmitQuizRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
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
        details.append({"question_id": q.id, "correct": is_correct, "correct_answer": q.correct_answer, "your_answer": student_answer})
    attempt = QuizAttempt(
        quiz_id=quiz.id, student_id=current_user.id, score=score,
        total_questions=len(questions), answers=req.answers,
        started_at=datetime.now(timezone.utc),
    )
    db.add(attempt)
    db.commit()
    return {"score": score, "total": len(questions), "details": details}

@router.get("/results")
def get_results(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    attempts = db.query(QuizAttempt).filter(QuizAttempt.student_id == current_user.id).all()
    return [{"quiz_id": a.quiz_id, "score": a.score, "total": a.total_questions, "submitted_at": str(a.submitted_at)} for a in attempts]
```

Register in `main.py`:
```python
from app.routers import auth, students
app.include_router(students.router)
```

**Step 5: Run test — expect PASS**

```bash
pytest backend/tests/test_students.py -v
```

**Step 6: Commit**

```bash
git add backend/app/schemas/student.py backend/app/routers/students.py backend/tests/test_students.py
git commit -m "feat: add student API routes (upload, reviewer, quiz, submit)"
```

---

## Task 9: Teacher API Routes

**Files:**
- Create: `backend/app/schemas/teacher.py`
- Create: `backend/app/routers/teachers.py`
- Create: `backend/tests/test_teachers.py`

**Step 1: Write failing test**

```python
# backend/tests/test_teachers.py
import random

def _auth(client, role="teacher"):
    r = random.randint(1, 99999)
    client.post("/api/auth/register", json={
        "email": f"t{r}@t.com", "username": f"t{r}", "password": "pass", "role": role
    })
    resp = client.post("/api/auth/login", json={"email": f"t{r}@t.com", "password": "pass"})
    return resp.json()["access_token"]

def test_create_classroom(client):
    token = _auth(client, "teacher")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 201
    assert "access_code" in resp.json()
    assert len(resp.json()["access_code"]) == 6

def test_join_classroom(client):
    t_token = _auth(client, "teacher")
    s_token = _auth(client, "student")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {t_token}"})
    code = resp.json()["access_code"]
    join_resp = client.post("/api/classroom/join", json={"access_code": code}, headers={"Authorization": f"Bearer {s_token}"})
    assert join_resp.status_code == 200

def test_get_classroom_students(client):
    t_token = _auth(client, "teacher")
    s_token = _auth(client, "student")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {t_token}"})
    code = resp.json()["access_code"]
    cid = resp.json()["id"]
    client.post("/api/classroom/join", json={"access_code": code}, headers={"Authorization": f"Bearer {s_token}"})
    detail = client.get(f"/api/teacher/classroom/{cid}", headers={"Authorization": f"Bearer {t_token}"})
    assert detail.status_code == 200
    assert len(detail.json()["students"]) == 1
```

**Step 2: Run test — expect FAIL**

**Step 3: Implement schemas**

```python
# backend/app/schemas/teacher.py
from pydantic import BaseModel

class CreateClassroomRequest(BaseModel):
    name: str

class ClassroomResponse(BaseModel):
    id: int
    name: str
    access_code: str

class JoinClassroomRequest(BaseModel):
    access_code: str

class CreateClassroomQuizRequest(BaseModel):
    classroom_id: int
    pdf_id: int
    difficulty: str
    quiz_type: str
    time_limit: int | None = None
```

**Step 4: Implement router**

```python
# backend/app/routers/teachers.py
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

router = APIRouter(tags=["teacher"])
quiz_engine = QuizEngine()

def _generate_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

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
        raise HTTPException(status_code=400, detail="Already joined")
    member = ClassroomMember(classroom_id=classroom.id, student_id=current_user.id)
    db.add(member)
    db.commit()
    return {"message": "Joined successfully", "classroom_id": classroom.id}

@router.post("/api/teacher/upload-pdf")
def teacher_upload_pdf(classroom_id: int, file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    text = extract_text_from_pdf(file_path)
    pdf_doc = PDFDocument(filename=file.filename, extracted_text=text, uploaded_by=current_user.id, classroom_id=classroom_id)
    db.add(pdf_doc)
    db.commit()
    db.refresh(pdf_doc)
    return {"pdf_id": pdf_doc.id}

@router.post("/api/teacher/create-quiz")
def teacher_create_quiz(req: CreateClassroomQuizRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can create quizzes")
    pdf = db.query(PDFDocument).filter(PDFDocument.id == req.pdf_id).first()
    if not pdf:
        raise HTTPException(status_code=404, detail="PDF not found")
    questions_data = quiz_engine.generate(pdf.extracted_text, req.difficulty, req.quiz_type)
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
```

Register in `main.py`:
```python
from app.routers import auth, students, teachers
app.include_router(teachers.router)
```

**Step 5: Run tests**

```bash
pytest backend/tests/test_teachers.py -v
```
Expected: PASS

**Step 6: Commit**

```bash
git add backend/app/schemas/teacher.py backend/app/routers/teachers.py backend/tests/test_teachers.py
git commit -m "feat: add teacher API routes (classroom, quiz creation, results)"
```

---

## Task 10: Frontend Scaffolding

**Files:**
- Create: `frontend/` via Vite + React

**Step 1: Scaffold React project**

```bash
cd frontend && npm create vite@latest . -- --template react && npm install
npm install react-router-dom axios
```

**Step 2: Create API service**

```javascript
// frontend/src/services/api.js
import axios from "axios";

const api = axios.create({ baseURL: "http://localhost:8000/api" });

api.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});

export default api;
```

**Step 3: Create App with routing**

```jsx
// frontend/src/App.jsx
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import StudentDashboard from "./pages/StudentDashboard";
import TeacherDashboard from "./pages/TeacherDashboard";
import ReviewerView from "./pages/ReviewerView";
import QuizSettings from "./pages/QuizSettings";
import TakeQuiz from "./pages/TakeQuiz";
import QuizResults from "./pages/QuizResults";
import ClassroomView from "./pages/ClassroomView";

function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/student" element={<StudentDashboard />} />
                <Route path="/teacher" element={<TeacherDashboard />} />
                <Route path="/student/reviewer/:id" element={<ReviewerView />} />
                <Route path="/student/quiz-settings/:id" element={<QuizSettings />} />
                <Route path="/quiz/:id" element={<TakeQuiz />} />
                <Route path="/quiz/:id/results" element={<QuizResults />} />
                <Route path="/teacher/classroom/:id" element={<ClassroomView />} />
                <Route path="/" element={<Navigate to="/login" />} />
            </Routes>
        </BrowserRouter>
    );
}

export default App;
```

**Step 4: Commit**

```bash
git add frontend/
git commit -m "feat: scaffold React frontend with routing"
```

---

## Task 11: Frontend Auth Pages (Login + Register)

**Files:**
- Create: `frontend/src/pages/Login.jsx`
- Create: `frontend/src/pages/Register.jsx`

**Step 1: Implement Login page**

```jsx
// frontend/src/pages/Login.jsx
import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";

export default function Login() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            const { data } = await api.post("/auth/login", { email, password });
            localStorage.setItem("token", data.access_token);
            const me = await api.get("/auth/me");
            localStorage.setItem("user", JSON.stringify(me.data));
            navigate(me.data.role === "teacher" ? "/teacher" : "/student");
        } catch {
            setError("Invalid credentials");
        }
    };

    return (
        <div style={{ maxWidth: 400, margin: "80px auto", padding: 24 }}>
            <h1>Login</h1>
            {error && <p style={{ color: "red" }}>{error}</p>}
            <form onSubmit={handleSubmit}>
                <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <button type="submit" style={{ width: "100%", padding: 10 }}>Login</button>
            </form>
            <p>Don't have an account? <Link to="/register">Register</Link></p>
        </div>
    );
}
```

**Step 2: Implement Register page**

```jsx
// frontend/src/pages/Register.jsx
import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";

export default function Register() {
    const [form, setForm] = useState({ email: "", username: "", password: "", role: "student" });
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await api.post("/auth/register", form);
            navigate("/login");
        } catch (err) {
            setError(err.response?.data?.detail || "Registration failed");
        }
    };

    return (
        <div style={{ maxWidth: 400, margin: "80px auto", padding: 24 }}>
            <h1>Register</h1>
            {error && <p style={{ color: "red" }}>{error}</p>}
            <form onSubmit={handleSubmit}>
                <input type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <input placeholder="Username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <input type="password" placeholder="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }}>
                    <option value="student">Student</option>
                    <option value="teacher">Teacher</option>
                </select>
                <button type="submit" style={{ width: "100%", padding: 10 }}>Register</button>
            </form>
            <p>Already have an account? <Link to="/login">Login</Link></p>
        </div>
    );
}
```

**Step 3: Commit**

```bash
git add frontend/src/pages/Login.jsx frontend/src/pages/Register.jsx
git commit -m "feat: add login and register pages"
```

---

## Task 12: Frontend Student Pages

**Files:**
- Create: `frontend/src/pages/StudentDashboard.jsx`
- Create: `frontend/src/pages/ReviewerView.jsx`
- Create: `frontend/src/pages/QuizSettings.jsx`
- Create: `frontend/src/pages/TakeQuiz.jsx`
- Create: `frontend/src/pages/QuizResults.jsx`

**Step 1: StudentDashboard** — PDF upload + past results list
**Step 2: ReviewerView** — displays overview, key terminologies, study points + "Proceed to Quiz" button
**Step 3: QuizSettings** — difficulty + quiz type selectors
**Step 4: TakeQuiz** — renders MCQ (radio buttons) or fill-in-blank (text inputs) + optional countdown timer
**Step 5: QuizResults** — score display + answer review

Each page calls the corresponding `/api/student/*` endpoint via the api service. Timer is a `useEffect` countdown that auto-submits when reaching zero.

**Step 6: Commit**

```bash
git add frontend/src/pages/
git commit -m "feat: add student pages (dashboard, reviewer, quiz, results)"
```

---

## Task 13: Frontend Teacher Pages

**Files:**
- Create: `frontend/src/pages/TeacherDashboard.jsx`
- Create: `frontend/src/pages/ClassroomView.jsx`

**Step 1: TeacherDashboard** — list classrooms + create new classroom form
**Step 2: ClassroomView** — student list, upload PDF, create quiz form (difficulty, type, timer toggle)

Each page calls `/api/teacher/*` endpoints.

**Step 3: Commit**

```bash
git add frontend/src/pages/TeacherDashboard.jsx frontend/src/pages/ClassroomView.jsx
git commit -m "feat: add teacher pages (dashboard, classroom view)"
```

---

## Task 14: Integration Testing + Polish

**Step 1:** Run full backend test suite: `pytest backend/tests/ -v`
**Step 2:** Start backend: `cd backend && uvicorn app.main:app --reload`
**Step 3:** Start frontend: `cd frontend && npm run dev`
**Step 4:** Manual end-to-end test: register → upload PDF → view reviewer → take quiz → see results
**Step 5:** Fix any issues found
**Step 6:** Final commit

```bash
git add -A
git commit -m "feat: complete quiz generator MVP"
```
