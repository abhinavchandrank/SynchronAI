from __future__ import annotations

from typing import Iterator, Literal
from uuid import NAMESPACE_DNS, uuid5

import ollama
from chromadb import (
    Client,
    Collection,
    Documents,
    EmbeddingFunction,
    Embeddings,
    PersistentClient,
)

from ._templates import system_message, user_message


class RAGEngine:
    def __init__(
        self,
        embedder: EmbeddingFunction,
        model: str,
        *,
        persist_path: str | None = None,
        collection_name: str = "default",
    ) -> None:
        self.__embedder = embedder
        self.__ollama_model = model
        self.__chroma_client = (
            PersistentClient(path=persist_path) if persist_path else Client()
        )
        self.__collection = self.__chroma_client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.__embedder,
            configuration={"hnsw": {"space": "cosine"}},
        )

    @property
    def embedder(self) -> EmbeddingFunction:
        return self.__embedder

    @property
    def chroma_collection(self) -> Collection:
        return self.__collection

    @staticmethod
    def __data_indexer(data: list[str]) -> dict[str, str]:
        processed_data = {}
        for chunk in data:
            uid = uuid5(namespace=NAMESPACE_DNS, name=chunk)
            processed_data[str(uid)] = chunk
        return processed_data

    def add_data(self, data: list[str], *, upsert: bool = False) -> None:
        indexed_data = self.__data_indexer(data)
        ids = list(indexed_data.keys())
        documents = list(indexed_data.values())
        if upsert:
            self.chroma_collection.upsert(
                ids=ids,
                documents=documents,
            )
        else:
            self.chroma_collection.add(
                ids=ids,
                documents=documents,
            )

    def clear_collection(self) -> None:
        ids = self.chroma_collection.get()["ids"]
        self.chroma_collection.delete(ids=ids)

    def query_data(
        self,
        query: str,
        *,
        n_results: int = 30,
    ) -> dict:
        return self.chroma_collection.query(
            query_texts=query,
            n_results=n_results,
            include=["documents", "distances", "data", "metadatas"],
        )

    def ask(
        self,
        query: str,
        *,
        max_distance: float = 0.8,
        stream: Literal[True, False] = False,
    ) -> Iterator[str] | str:
        retrieved_docs = self.query_data(query=query)
        documents = retrieved_docs["documents"][0]
        distances = retrieved_docs["distances"][0]
        relevant_documents = [
            documents[i] for i, dist in enumerate(distances) if dist < max_distance
        ]
        system_template = system_message.format(context="\n".join(relevant_documents))
        user_template = user_message.format(query=query)
        response = ollama.chat(
            model=self.__ollama_model,
            messages=[
                {"role": "system", "content": system_template},
                {"role": "user", "content": user_template},
            ],
            stream=stream,
        )
        if stream is False:
            return response.message.content
        else:
            for chunk in response:
                yield chunk.message.content


class Embedder(EmbeddingFunction):
    def __init__(self, model: str) -> None:
        self.__model = model

    def __call__(self, input: Documents) -> Embeddings:
        if isinstance(input, str):
            input = [input]
        return ollama.embed(
            model=self.__model,
            input=input,
        ).embeddings
