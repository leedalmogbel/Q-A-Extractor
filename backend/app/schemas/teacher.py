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
