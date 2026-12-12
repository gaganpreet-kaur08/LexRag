import os
from dotenv import load_dotenv
import streamlit as st
load_dotenv()

class Settings:
    try: 
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    CHROMA_PATH = "./chroma_db"
 