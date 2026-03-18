import json
import os
import random
from typing import Literal

import streamlit as st

from ..metadata import (
    GeneratedAIRespModel,
    QuestionModel,
    StructuredQuizModel,
    UserModel,
)

DATASTORE: str = r"src\datasets\datastore.jsonl"
USERSTORE: str = r"src\datasets\userstore.jsonl"
QUIZMETASTORE: str = r"src\datasets\quizmetastore.jsonl"
AIRESPSTORE: str = r"src\datasets\airespstore.jsonl"


class DataEngine:
    def __init__(self) -> None:
        self.__datastore: list = self.__get_data(
            path=DATASTORE, metaclass=QuestionModel
        )
        self.__userstore: list = self.__get_data(path=USERSTORE, metaclass=UserModel)
        self.__quizmetastore: list = self.__get_data(
            path=QUIZMETASTORE, metaclass=StructuredQuizModel
        )
        self.__airespstore: list = self.__get_data(
            path=AIRESPSTORE, metaclass=GeneratedAIRespModel
        )

    @staticmethod
    def __get_data(
        path: str,
        metaclass: QuestionModel
        | UserModel
        | StructuredQuizModel
        | GeneratedAIRespModel,
    ) -> list[QuestionModel | UserModel | StructuredQuizModel | GeneratedAIRespModel]:
        with open(file=path, mode="r", encoding="utf-8") as f:
            data = f.readlines()
        return [metaclass(**json.loads(x)) for x in data]

    @staticmethod
    def __add_data(
        path: str, data: UserModel | StructuredQuizModel | GeneratedAIRespModel
    ) -> None:
        with open(file=path, mode="a", encoding="utf-8") as f:
            dumped_data = data.model_dump_json()
            if os.path.getsize(path) != 0:
                dumped_data = "\n" + dumped_data
            f.write(dumped_data)

    @property
    def datastore(self) -> list[QuestionModel]:
        return self.__datastore

    @property
    def userstore(self) -> list[UserModel]:
        return self.__userstore

    @property
    def quizmetastore(self) -> list[StructuredQuizModel]:
        return self.__quizmetastore

    @property
    def airespstore(self) -> dict[str, GeneratedAIRespModel]:
        return self.__airespstore

    def add_data(
        self,
        *,
        user: UserModel | None = None,
        quizmeta: StructuredQuizModel | None = None,
        airesponse: GeneratedAIRespModel | None = None,
    ) -> None:
        if user:
            self.__add_data(path=USERSTORE, data=user)
            self.__userstore.append(user)
        if quizmeta:
            self.__add_data(path=QUIZMETASTORE, data=quizmeta)
            self.__quizmetastore.append(quizmeta)
        if airesponse:
            self.__add_data(path=AIRESPSTORE, data=airesponse)
            self.__airespstore.append(airesponse)

    def generate_questions(
        self,
        *,
        subject: Literal["Physics", "Chemistry", "Mathematics", "Mixed"],
        total_questions: int,
    ) -> dict[str, QuestionModel]:
        if subject == "Mixed":
            questions = random.sample(self.datastore, total_questions)
        else:
            filtered = list(filter(lambda x: x.subject == subject, self.datastore))
            questions = random.sample(filtered, total_questions)
        st.write(questions)
        return {str(k): v for k, v in enumerate(questions, start=1)}
