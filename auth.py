import streamlit as st
from database import add_user, verify_user, init_db

# Initialize the DB once
init_db()

def auth_ui():
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if not st.session_state["logged_in"]:
        tab1, tab2 = st.tabs(["Login", "Sign Up"])

        with tab1:
            st.subheader("Login")
            u1 = st.text_input("Username", key="login_user")
            p1 = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login"):
                if verify_user(u1, p1):
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = u1
                    st.rerun()
                else:
                    st.error("Invalid username or password")

        with tab2:
            st.subheader("Create New Account")
            u2 = st.text_input("Choose Username", key="reg_user")
            p2 = st.text_input("Choose Password", type="password", key="reg_pass")
            if st.button("Register"):
                if u2 and p2:
                    if add_user(u2, p2):
                        st.success("Account created! Please login.")
                    else:
                        st.error("Username already exists.")
                else:
                    st.warning("Please fill all fields.")
        return False
    return True