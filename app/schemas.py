
from pydantic import BaseModel, ConfigDict, Field


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class NoteOut(BaseModel):
    id: int
    title: str
    content: str

    model_config = ConfigDict(from_attributes=True)

class AIQuestion(BaseModel):
    question: str = Field(min_length=1)

class AIResponse(BaseModel):
    id: int
    question: str
    answer: str

    model_config = ConfigDict(from_attributes=True)
