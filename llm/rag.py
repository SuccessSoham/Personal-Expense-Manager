import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
import pandas as pd
import os
import time
from typing import Callable, Any

# --- Rate Limiting ---
def rate_limiter(requests_per_minute: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """A simple rate limiter to avoid hitting API limits."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        last_called = 0
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            nonlocal last_called
            elapsed = time.time() - last_called
            if elapsed < 60 / requests_per_minute:
                time.sleep((60 / requests_per_minute) - elapsed)
            last_called = time.time()
            return func(*args, **kwargs)
        return wrapper
    return decorator

@st.cache_resource
def create_agent(df: pd.DataFrame):
    """Creates a pandas dataframe agent."""
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, convert_system_message_to_human=True)
    agent = create_pandas_dataframe_agent(llm, df, verbose=True, agent_executor_kwargs={"handle_parsing_errors":True}, allow_dangerous_code=True)
    return agent

@rate_limiter(15)
def get_gemini_response(query: str, df: pd.DataFrame) -> str:
    """Gets a response from the Gemini LLM using the pandas agent."""
    agent = create_agent(df)
    try:
        response = agent.invoke(query)
        return response["output"]
    except Exception as e:
        return f"An error occurred: {e}"
