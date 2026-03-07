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
