import json
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class UserDetailModel(BaseModel):
    username: str
    email: str


class UserModel(BaseModel):
    userdetail: UserDetailModel
    password: str


class QuestionModel(BaseModel):
    subject: Literal["Physics", "Chemistry", "Mathematics"]
    question: str
    options: list[str]
    answer: str

    @classmethod
    @field_validator("options", mode="before")
    def validate_options(cls, options: list[str] | str) -> list[str]:
        if isinstance(options, str):
            return json.loads(options)
        else:
            return options


class QuizHeaderModel(BaseModel):
    timer: int = Field(default=60, validate_default=True)
    index: int = Field(default=1, validate_default=True)
    dated: str = Field(
        default_factory=lambda: datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        validate_default=True,
    )


class QuizModel(BaseModel):
    header: QuizHeaderModel = Field(default={}, validate_default=True)
    subject: Literal["Physics", "Chemistry", "Mathematics", "Mixed"]
    scorer: Literal["Default", "Dynamic"]
    questions: dict[str, QuestionModel]
    user_responses: dict[str, str] = Field(default={}, validate_default=True)
    ai_responses: dict[str, str] = Field(default={}, validate_default=True)
    score: list[int] = Field(default=[0, 0], validate_default=True)


class StructuredQuizModel(BaseModel):
    username: str
    quiz: QuizModel


class GeneratedAIRespModel(BaseModel):
    question: str
    answer: str
