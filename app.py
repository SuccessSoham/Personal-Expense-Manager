import streamlit as st
import os
from dotenv import load_dotenv
from utils.data import load_data
from auth.login import login_page
from ui.dashboard import dashboard
from llm.rag import get_gemini_response

# Load environment variables
load_dotenv()

def main():
    """Main function to run the Streamlit app."""
    st.set_page_config(page_title="Personal Expense Manager", layout="wide")
    st.title("Personal Expense Manager")

    if not os.environ.get("GOOGLE_API_KEY"):
        st.error("API keys are not configured. Please add them to the .env file.")
        return

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if not st.session_state["logged_in"]:
        login_page()
    else:
        username = st.session_state.get("username", "Guest")
        st.sidebar.header(f"Welcome, {username}!")
        if st.sidebar.button("Logout"):
            # Clear session state on logout
            for key in st.session_state.keys():
                del st.session_state[key]
            st.rerun()

        uploaded_file = st.sidebar.file_uploader("Upload your Transactions.xlsx file", type=["xlsx"])

        if uploaded_file is not None:
            st.session_state['uploaded_file'] = uploaded_file

        df = None
        if 'uploaded_file' in st.session_state:
            df = load_data(st.session_state['uploaded_file'])
        else:
            # Fallback for local development
            df = load_data()

        if df is not None and not df.empty:
            dashboard(df)

            st.header("Chat with Your Financial Data")
            user_query = st.text_input("Ask a question about your transactions:")

            if user_query:
                with st.spinner("Thinking..."):
                    response = get_gemini_response(user_query, df)
                    st.write(response)
                    st.session_state["chatbot_insights"] = response
            
            if "chatbot_insights" in st.session_state:
                if st.sidebar.button("Export Chatbot Insights"):
                    txt = st.session_state["chatbot_insights"]
                    st.sidebar.download_button(
                        label="Download Insights",
                        data=txt,
                        file_name="chatbot_insights.txt",
                        mime="text/plain",
                    )
        else:
            st.info("Please upload your 'Transactions.xlsx' file to get started.")

if __name__ == "__main__":
    main()