import streamlit as st

from ...metadata import QuestionModel, QuizModel


def navigable_pages() -> None:
    st.sidebar.title("Page Navigator :material/explore:")
    options = [
        ":material/home: **Dashboard**",
        ":material/construction: **Quiz Builder**",
        ":material/network_intelligence: **Ask AI**",
    ]
    captions = [
        "Your profile overview",
        "Customize your own quiz",
        "Chat with our AI assistant",
    ]
    navigator = st.sidebar.radio(
        " ", options, captions=captions, label_visibility="collapsed"
    )
    if navigator == ":material/home: **Dashboard**":
        dashboard_page()
    elif navigator == ":material/construction: **Quiz Builder**":
        quizbuilder_page()
    elif navigator == ":material/network_intelligence: **Ask AI**":
        askai_page()


def dashboard_page() -> None:
    user = st.session_state.current_user
    _, col, _ = st.columns([0.1, 1.25, 0.1], gap="small", vertical_alignment="center")
    col.title("Welcome to your Dashboard :material/home:", anchor=False)
    container = st.empty()
    with container.container(key="container-filtering-dashboardpage"):
        with st.spinner("Fetching quiz attempts", show_time=True):
            filtered_quizmetas = list(
                filter(
                    lambda x: user.userdetail.username == x.username,
                    st.session_state.data_engine.quizmetastore,
                )
            )
            if filtered_quizmetas:
                for idx, quizmeta in enumerate(filtered_quizmetas, start=1):
                    st.divider()
                    col1, col2 = st.columns([1, 0.19], vertical_alignment="center")
                    st.caption(" ")
                    col1.header(f"Attempt {idx}", anchor=False, divider="red")
                    col3, col4, col5 = st.columns([1, 0.8, 0.8])
                    score = quizmeta.quiz.score
                    col3.write(f"- You have scored {score[0]} out of {score[1]}")
                    col4.write(f"- Quiz Subject: {quizmeta.quiz.subject}")
                    col4.write(f"- Quiz Type: {quizmeta.quiz.scorer}")
                    col5.caption(f"Recorded at {quizmeta.quiz.header.dated}")
                    if col2.button(
                        "Review",
                        key=f"button-reviewquiz-dashboard{idx}",
                        icon=":material/rubric:",
                    ):
                        st.session_state.review_meta = quizmeta
                        st.rerun()
            else:
                container.write(
                    "It appears you have not given any quizzes yet. You can start now by heading over to the Quiz Builder page!"
                )


def quizbuilder_page() -> None:
    _, col, _ = st.columns([0.1, 0.37, 0.1], gap="small", vertical_alignment="center")
    col.title("Build your own Quiz :material/construction:", anchor=False)
    st.caption(" ")
    with st.container(key="container-quizbuilder", border=True):
        subject = st.pills(
            ":material/view_agenda: **Subject**",
            ["Physics", "Chemistry", "Mathematics", "Mixed"],
            default="Mixed",
        )
        col1, col2 = st.columns([0.5, 1.5])
        total_questions = col1.pills(
            ":material/comic_bubble: **Number of questions**", [15, 30, 60], default=15
        )
        col2.caption("You have a time limit of `2 minutes` per question")
        col1, col2 = st.columns([0.5, 1.5])
        scorer = col1.pills(
            ":material/workspace_premium: **Scoring method**",
            ["Default", "Dynamic"],
            default="Default",
        )
        col2.caption("Default -> Correct: `+1` Incorrect: `-0`")
        col2.caption("Dynamic -> Correct: `+4` Incorrect: `-1`")
        st.caption(" ")
        if st.button("Start quiz!", key="button-startquiz-quizpage"):
            questions = st.session_state.data_engine.generate_questions(
                subject=subject, total_questions=total_questions
            )
            st.write([QuestionModel.model_validate(x) for x in questions.values()])
            st.session_state.quiz_meta = QuizModel(
                subject=subject, scorer=scorer, questions=questions
            )
            st.rerun()


def askai_page() -> None:
    _, col, _ = st.columns([0.1, 0.25, 0.1], gap="small", vertical_alignment="center")
    col.title("Ask me Anything :material/network_intelligence:", anchor=False)
    query = st.chat_input(placeholder="Enter your prompt...", key="askai-chatinput")
    if query:
        with st.chat_message("user"):
            st.write(query)
        with st.chat_message("assistant"):
            with st.spinner("Thinking...", show_time=True):
                model_response = st.session_state.rag_engine.ask(query, stream=True)
                st.write_stream(model_response)
