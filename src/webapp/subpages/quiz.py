import streamlit as st

from ...metadata import GeneratedAIRespModel, StructuredQuizModel


def get_score() -> None:
    if st.session_state.quiz_meta.scorer == "Default":
        correct = 1
        incorrect = 0
    else:
        correct = 4
        incorrect = 1
    score = 0
    for key, value in st.session_state.quiz_meta.user_responses.items():
        if st.session_state.quiz_meta.questions[key].answer == value:
            score += correct
        else:
            score -= incorrect
    return [score, len(st.session_state.quiz_meta.questions) * correct]


def get_airesponse(question: str) -> GeneratedAIRespModel:
    with st.spinner("Thinking...", show_time=True):
        model_response = st.session_state.rag_engine.ask(question, stream=True)
        streamed_response = st.write_stream(model_response)
        structured_response = GeneratedAIRespModel(
            question=question, answer=streamed_response.strip()
        )
        return structured_response


@st.fragment(run_every=1)
def countdown() -> None:
    if st.session_state.additionals["timer_paused"]:
        st.text("Timer has been paused...")
    else:
        questions = st.session_state.quiz_meta.questions
        current_index = st.session_state.quiz_meta.header.index
        timer = st.session_state.quiz_meta.header.timer
        st.text(f"Time remaining for this question: {timer} seconds")
        if timer <= 0:
            if current_index != len(questions):
                st.session_state.additionals["confirmed_selection"] = False
                st.session_state.quiz_meta.header.index += 1
                st.session_state.quiz_meta.header.timer = 120
                st.rerun(scope="app")
            else:
                st.session_state.quiz_meta.header.timer = 0
                st.session_state.quiz_meta.score = get_score()
                st.session_state.additionals["confirmed_selection"] = False
                st.session_state.review_meta = StructuredQuizModel(
                    username=st.session_state.current_user.userdetail.username,
                    quiz=st.session_state.quiz_meta,
                )
                st.session_state.data_engine.add_data(
                    quizmeta=st.session_state.review_meta
                )
                st.session_state.quiz_meta = None
                st.rerun(scope="app")
        else:
            st.session_state.quiz_meta.header.timer -= 1


@st.fragment(run_every=0)
def quiz_page() -> None:
    meta = st.session_state.quiz_meta
    current_index = str(meta.header.index)
    current_question_data = meta.questions[current_index]
    current_question = current_question_data.question.strip()
    col1, col2 = st.columns([5, 1], gap="large", vertical_alignment="center")
    col1.title(f"Question {current_index}", anchor=False)
    col2.caption(current_question_data.subject)
    st.header(current_question, anchor=False)
    confirmed_selection = st.session_state.additionals["confirmed_selection"]
    selection = st.radio(
        label=" ",
        options=current_question_data.options,
        index=None,
        label_visibility="collapsed",
        disabled=confirmed_selection,
    )
    col1, col2, col3 = st.columns([1.8, 0.7, 0.55], gap="small")
    container = st.empty()
    st.caption("   ")
    if confirmed_selection:
        if selection == current_question_data.answer:
            st.success("Your answer is correct!")
        else:
            st.error("Your answer is incorrect!")
            if container.button(
                "Learn why?", key="button-askai-quizpages", icon=":material/help:"
            ):
                with container.container(key="container-askai-quizpage"):
                    stored_response = None
                    for x in st.session_state.data_engine.airespstore:
                        if current_question == x.question:
                            stored_response = x.answer
                            break
                    if stored_response:
                        st.write_stream(x for x in stored_response)
                        st.session_state.quiz_meta.ai_responses[current_index] = (
                            stored_response
                        )
                    else:
                        response = get_airesponse(question=current_question)
                        st.session_state.data_engine.add_data(airesponse=response)
                        st.session_state.quiz_meta.ai_responses[current_index] = (
                            response.answer
                        )
    else:
        if selection:
            st.session_state.quiz_meta.user_responses[current_index] = selection
            if col1.button(
                "Confirm answer",
                key="button-confirmanswer-quizpage",
                icon=":material/task_alt:",
            ):
                st.session_state.additionals["confirmed_selection"] = True
                st.session_state.additionals["timer_paused"] = True
                st.rerun()
    if col2.button(
        "Next question",
        key="button-nextquestion-quizpage",
        icon=":material/double_arrow:",
        disabled=st.session_state.quiz_meta.header.index
        == len(st.session_state.quiz_meta.questions),
    ):
        st.session_state.additionals["confirmed_selection"] = False
        st.session_state.additionals["timer_paused"] = False
        st.session_state.quiz_meta.header.timer = 120
        st.session_state.quiz_meta.header.index += 1
        st.rerun()
    if col3.button(
        "End quiz", key="button-endquiz-quizpage", icon=":material/stop_circle:"
    ):
        st.session_state.quiz_meta.header.timer = 0
        st.session_state.quiz_meta.score = get_score()
        st.session_state.additionals["confirmed_selection"] = False
        st.session_state.review_meta = StructuredQuizModel(
            username=st.session_state.current_user.userdetail.username,
            quiz=st.session_state.quiz_meta,
        )
        st.session_state.data_engine.add_data(quizmeta=st.session_state.review_meta)
        st.session_state.quiz_meta = None
        st.rerun()


def review_page() -> None:
    questions = st.session_state.review_meta.quiz.questions
    user_responses = st.session_state.review_meta.quiz.user_responses
    ai_responses = st.session_state.review_meta.quiz.ai_responses
    score = st.session_state.review_meta.quiz.score
    viewed_airesp = st.session_state.additionals["confirmed_viewairesp"]
    _, col, _ = st.columns([0.2, 0.8, 0.2], gap="small", vertical_alignment="center")
    col.title("Review your attempt :material/rubric:", anchor=False)
    _, col, _ = st.columns([0.2, 0.15, 0.2], gap="small", vertical_alignment="center")
    col.caption(f"You have scored {score[0]} out of {score[1]}")
    st.divider()
    for idx, question in questions.items():
        user_response = user_responses.get(idx, None)
        col1, col2 = st.columns([5, 1])
        col1.write(f"{idx} {question.question}")
        col2.caption(question.subject)
        user_selected_index = (
            question.options.index(user_response) if user_response else None
        )
        st.radio(
            " ",
            question.options,
            index=user_selected_index,
            key=f"radio-answers-reviewpage{idx}",
            disabled=True,
            label_visibility="collapsed",
        )
        if user_response is None:
            st.warning(
                "You have not answered this question.", icon=":material/pending:"
            )
        elif user_response == question.answer:
            st.success("Your answer was correct!", icon=":material/check_circle:")
        else:
            st.error(
                f"Your answer is incorrect!.\nThe correct answer is: **{question.answer}**",
                icon=":material/cancel:",
            )
            container = st.empty()
            if idx in viewed_airesp:
                response = ai_responses.get(idx, None)
                container.write(response)
            else:
                if container.button(
                    "Learn why?",
                    key=f"reviewpage-incorrectanswer{idx}",
                    icon=":material/help:",
                ):
                    st.session_state.additionals["confirmed_viewairesp"].append(idx)
                    with container.container(key=f"container-askai-reviewpage{idx}"):
                        if response := ai_responses.get(idx, None):
                            st.write_stream(x for x in response)
                        else:
                            stored_response = None
                            for x in st.session_state.data_engine.airespstore:
                                if question.question == x.question:
                                    stored_response = x.answer
                                    break
                            if stored_response:
                                st.write_stream(x for x in stored_response)
                                st.session_state.review_meta.quiz.ai_responses[idx] = (
                                    stored_response
                                )
                            else:
                                response = get_airesponse(question=question.question)
                                st.session_state.data_engine.add_data(
                                    airesponse=response
                                )
                                st.session_state.review_meta.quiz.ai_responses[idx] = (
                                    response.answer
                                )
        st.divider()
    if st.button(
        "End review",
        key="button-endreview-reviewpage",
        icon=":material/arrow_circle_left:",
    ):
        st.session_state.additionals["confirmed_viewairesp"].clear()
        st.session_state.review_meta = None
        st.rerun()
