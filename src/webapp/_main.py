import streamlit as st

from src.engine import DataEngine, Embedder, RAGEngine

from ._utils import populate_vectorstore
from .subpages.login import login_page, register_page
from .subpages.navigator import navigable_pages
from .subpages.quiz import countdown, quiz_page, review_page


class WebAppUI:
    def __init__(self, *, embedding_model: str, language_model: str):
        self.__embedding_model = embedding_model
        self.__language_model = language_model

    def state_setup(self) -> None:
        if "activated" not in st.session_state:
            st.session_state["activated"] = True
            st.session_state["authenticated"] = False
            st.session_state["current_user"] = None
            st.session_state["register_page"] = False
            st.session_state["quiz_meta"] = None
            st.session_state["review_meta"] = None
            st.session_state["rag_engine"] = RAGEngine(
                embedder=Embedder(model=self.__embedding_model),
                model=self.__language_model,
                persist_path=r"src/datasets/.chromadb",
            )
            st.session_state["data_engine"] = DataEngine()
            st.session_state["additionals"] = {
                "confirmed_selection": False,
                "confirmed_viewairesp": [],
                "timer_paused": False,
            }
            populate_vectorstore(
                st.session_state.rag_engine, st.session_state.data_engine
            )

    def run(self):
        self.state_setup()
        if not st.session_state.authenticated:
            if st.session_state.register_page:
                register_page()
            else:
                login_page()
        else:
            if st.session_state.quiz_meta:
                countdown()
                quiz_page()
            else:
                if st.session_state.review_meta:
                    review_page()
                else:
                    navigable_pages()
