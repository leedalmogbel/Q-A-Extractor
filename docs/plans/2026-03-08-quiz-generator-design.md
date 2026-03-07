# Quiz Generator System Design

## Overview

A web-based system that automatically generates quizzes from uploaded PDF files for Minor/GenEd courses. Supports Student and Teacher roles. Core logic is purely rule-based (no AI/LLM) — NLP + pattern matching for question generation from text-heavy content.

## Tech Stack

- **Backend:** FastAPI + SQLAlchemy + SQLite
- **Frontend:** React SPA
- **Auth:** JWT tokens
- **NLP:** spaCy + NLTK + scikit-learn (TF-IDF)
- **PDF:** PyMuPDF (fitz)
- **Architecture:** Monorepo (`/backend` + `/frontend`)

## Project Structure

```
quiz-generator/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry
│   │   ├── config.py            # Settings, DB URL, JWT secret
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── classroom.py
│   │   │   ├── quiz.py
│   │   │   └── result.py
│   │   ├── routers/             # API route handlers
│   │   │   ├── auth.py
│   │   │   ├── students.py
│   │   │   ├── teachers.py
│   │   │   └── quizzes.py
│   │   ├── services/            # Business logic
│   │   │   ├── pdf_service.py   # PDF text extraction
│   │   │   ├── nlp_service.py   # spaCy NLP processing
│   │   │   ├── quiz_engine.py   # Rule-based question generation
│   │   │   └── reviewer.py      # Summary/reviewer generation
│   │   └── schemas/             # Pydantic request/response models
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
└── README.md
```

## Data Models

### User
- id (int, PK)
- email (str, unique)
- username (str, unique)
- hashed_password (str)
- role (enum: "student" | "teacher")
- created_at (datetime)

### Classroom
- id (int, PK)
- name (str)
- access_code (str, unique, 6-char)
- teacher_id (FK -> User)
- created_at (datetime)

### ClassroomMember
- id (int, PK)
- classroom_id (FK -> Classroom)
- student_id (FK -> User)
- joined_at (datetime)

### PDFDocument
- id (int, PK)
- filename (str)
- extracted_text (text)
- uploaded_by (FK -> User)
- classroom_id (FK -> Classroom, nullable)
- created_at (datetime)

### Reviewer
- id (int, PK)
- pdf_id (FK -> PDFDocument)
- overview (text)
- key_terminologies (JSON) — list of {term, definition}
- main_study_points (JSON) — list of bullet points

### Quiz
- id (int, PK)
- pdf_id (FK -> PDFDocument)
- created_by (FK -> User)
- classroom_id (FK -> Classroom, nullable)
- difficulty (enum: easy | medium | hard)
- quiz_type (enum: multiple_choice | fill_in_blank)
- time_limit_seconds (int, nullable)
- created_at (datetime)

### Question
- id (int, PK)
- quiz_id (FK -> Quiz)
- question_text (str)
- correct_answer (str)
- options (JSON, nullable) — for MCQ: list of 4 options
- order (int)

### QuizAttempt
- id (int, PK)
- quiz_id (FK -> Quiz)
- student_id (FK -> User)
- score (int)
- total_questions (int)
- answers (JSON) — {question_id: student_answer}
- started_at (datetime)
- submitted_at (datetime)

## Quiz Engine (Rule-Based)

### PDF Extraction
PyMuPDF (fitz) to extract text from uploaded PDFs.

### NLP Pipeline (spaCy)
1. Sentence segmentation
2. Named Entity Recognition (NER)
3. Noun chunk extraction
4. Keyword extraction via TF-IDF (scikit-learn)

### Reviewer Generation
- **Overview:** First paragraph + topic sentences (first sentence of each section). Combined into coherent summary.
- **Key Terminologies:** Sentences with definition patterns ("X is defined as...", "X refers to...", "X is a..."). Fall back to top TF-IDF nouns with surrounding context.
- **Main Study Points:** Sentences with key entities and high TF-IDF terms. Clustered by topic.

### Question Generation Rules

| Difficulty | MCQ Strategy | Fill-in-the-Blank Strategy |
|---|---|---|
| Easy | Direct fact questions. Replace named entity with What/Who/Where. Distractors from other entities. | Remove key term from definition sentence. |
| Medium | Conceptual questions from topic sentences. Distractors from same section. | Remove concept/noun phrase from explanatory sentence. |
| Hard | Inference questions combining multi-sentence info. Distractors from different sections. | Remove term from complex contextual sentence. |

### Distractor Generation (MCQ)
- Same-type entities from document
- Semantically related noun chunks from different sections
- Shuffle option order randomly

### Question Count
~1 question per 200 words, capped at 20 for students, configurable by teachers.

## API Endpoints

### Auth
- `POST /api/auth/register` — register with role
- `POST /api/auth/login` — returns JWT
- `GET /api/auth/me` — current user

### Student
- `POST /api/student/upload-pdf` — upload PDF, returns reviewer
- `GET /api/student/reviewer/{pdf_id}` — get reviewer
- `POST /api/student/generate-quiz` — {pdf_id, difficulty, quiz_type}
- `POST /api/student/submit-quiz` — {quiz_id, answers} -> score
- `GET /api/student/results` — past attempts

### Teacher
- `POST /api/teacher/classroom` — create classroom
- `GET /api/teacher/classroom/{id}` — details + student list
- `POST /api/teacher/upload-pdf` — upload PDF for classroom
- `POST /api/teacher/create-quiz` — {classroom_id, pdf_id, difficulty, quiz_type, time_limit}
- `GET /api/teacher/quiz/{id}/results` — all student results

### Student (Classroom)
- `POST /api/classroom/join` — {access_code}
- `GET /api/classroom/{id}/quiz` — active quiz
- `POST /api/classroom/quiz/submit` — submit answers

## Frontend Pages

| Page | Route | Description |
|---|---|---|
| Login/Register | /login, /register | Auth forms with role selection |
| Student Dashboard | /student | Upload PDF, view past results |
| Reviewer View | /student/reviewer/:id | Overview, Key Terms, Study Points + "Proceed to Quiz" |
| Quiz Settings | /student/quiz-settings/:id | Select difficulty + quiz type |
| Take Quiz | /quiz/:id | Quiz interface with optional timer |
| Quiz Results | /quiz/:id/results | Score + answer review |
| Teacher Dashboard | /teacher | List classrooms, create new |
| Classroom View | /teacher/classroom/:id | Student list, upload PDF, create quiz |
| Quiz Monitor | /teacher/quiz/:id | View student submissions |

## Key Decisions

- **No AI/LLM** — all generation is rule-based NLP
- **Client-side timer** with server-side validation
- **SQLite** for simplicity (can migrate to PostgreSQL later)
- **JWT auth** — stateless, standard for SPA
- **Monorepo** — single project, simpler development
