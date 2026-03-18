import streamlit as st

from ...metadata import UserModel


def validate_user(userdetail: str, *, password: str | None = None) -> UserModel | None:
    for user in st.session_state.data_engine.userstore:
        if userdetail in (user.userdetail.username, user.userdetail.email):
            if not password:
                return user
            else:
                if password == user.password:
                    return user


def login_page() -> None:
    _, col, _ = st.columns([0.1, 1.55, 0.1], gap="small", vertical_alignment="center")
    col.title("Welcome back to SynchronAI :material/motion_blur:", anchor=False)
    st.divider()
    with st.container(key="container-loginpage"):
        st.caption(" ")
        userdetail = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Username or Email ID",
            key="input-userdetail-loginpage",
            icon=":material/signature:",
        )
        password = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Password",
            type="password",
            key="input-password-loginpage",
            icon=":material/lock_person:",
        )
        st.divider()
        st.caption(" ")
        col1, col2 = st.columns([0.3, 1.8], gap="small", vertical_alignment="center")
        if col1.button(
            "Login", key="button-login-loginpage", icon=":material/check_circle:"
        ):
            if userdetail.strip() == "" or password.strip() == "":
                st.error("Please fill out all the fields!", icon=":material/cancel:")
            else:
                if user := validate_user(userdetail=userdetail, password=password):
                    st.session_state.authenticated = True
                    st.session_state.current_user = user
                    st.rerun()
                else:
                    st.error("Incorrect information!", icon=":material/cancel:")
        if col2.button(
            "Register instead?",
            key="button-register-loginpage",
            icon=":material/person_add:",
        ):
            st.session_state.register_page = True
            st.rerun()


def register_page() -> None:
    _, col, _ = st.columns([0.1, 0.34, 0.1], gap="small", vertical_alignment="center")
    col.title("Create an account :material/person_add:", anchor=False)
    st.divider()
    with st.container(key="container-registerpage"):
        st.caption(" ")
        username = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Username",
            key="input-username-registerpage",
            icon=":material/id_card:",
        )
        email = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Email ID",
            key="input-email-registerpage",
            icon=":material/mail:",
        )
        password = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Password",
            type="password",
            key="input-password-registerpage",
            icon=":material/lock_person:",
        )
        confirm_password = st.text_input(
            " ",
            label_visibility="collapsed",
            placeholder="Confirm password",
            type="password",
            key="input-confirmpassword-registerpage",
            icon=":material/password:",
        )
        st.divider()
        st.caption(" ")
        col1, col2 = st.columns([0.5, 1.8], gap="small", vertical_alignment="center")
        if col1.button(
            "Back to Login",
            key="button-backtologin-registerpage",
            icon=":material/arrow_circle_left:",
        ):
            st.session_state.register_page = False
            st.rerun()
        if col2.button(
            "Confirm Details",
            key="button-confirm-registerpage",
            icon=":material/check_circle:",
        ):
            if (
                (username.strip() == "")
                or (email.strip() == "")
                or (password.strip() == "")
                or (confirm_password.strip() == "")
            ):
                st.error("Please fill out all the fields!", icon=":material/cancel:")
            else:
                if validate_user(userdetail=username) or validate_user(
                    userdetail=email
                ):
                    st.error("Account already exists!", icon=":material/cancel:")
                else:
                    if password == confirm_password:
                        user = UserModel(
                            userdetail={"username": username, "email": email},
                            password=password,
                        )
                        st.session_state.data_engine.add_data(user=user)
                        st.session_state.register_page = False
                        st.rerun()
                    else:
                        st.error(
                            "Your passwords do not match!", icon=":material/cancel:"
                        )
