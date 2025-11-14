
import streamlit as st

def login_page():
    """Displays the login page and handles user authentication."""
    st.header("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        # Mock user credentials
        users = {
            "soham": "gangulyson",
            "kana": "gangulymom",
        }
        if username in users and users[username] == password:
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.rerun()
        else:
            st.error("Invalid username or password")
