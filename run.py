import streamlit as st
import os
import tempfile
import time
import random
import datetime
from gtts import gTTS
import speech_recognition as sr

from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate

# ---------------- 1. PAGE CONFIG (MUST BE FIRST & ONLY ONCE) ----------------
st.set_page_config(page_title="EduBUN | AI Learning Platform", layout="wide", page_icon="🎓")

# ---------------- API ----------------
GROQ_KEY = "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"
os.environ["GROQ_API_KEY"] = GROQ_KEY

# ---------------- 2. INTEGRATED CSS ----------------
def local_css():
    st.markdown("""
    <style>
        .stApp {
            background: radial-gradient(circle at top right, #0a192f, #020617);
            color: #e2e8f0;
            font-family: 'Inter', -apple-system, sans-serif;
        }
        .block-container {
            padding-top: 2rem;
            max-width: 900px !important;
        }
        section[data-testid="stSidebar"] {
            background-color: #020617 !important;
            border-right: 1px solid rgba(0, 212, 255, 0.1);
        }
        .main-card {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(12px);
            border-radius: 16px;
            padding: 3rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
            margin-bottom: 2rem;
            text-align: center;
        }
        h1 {
            font-weight: 800 !important;
            letter-spacing: -0.05em !important;
            background: linear-gradient(135deg, #ffffff 0%, #00d4ff 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 3.5rem !important;
        }
        h2, h3 {
            color: #00d4ff !important;
            font-weight: 600 !important;
        }
        div.stButton > button {
            background-color: transparent !important;
            color: #00d4ff !important;
            border: 1px solid #00d4ff !important;
            border-radius: 8px !important;
            padding: 0.6rem 2rem !important;
            font-weight: 500 !important;
            transition: all 0.3s ease !important;
            text-transform: none !important;
        }
        div.stButton > button:hover {
            background-color: rgba(0, 212, 255, 0.1) !important;
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.2) !important;
            border: 1px solid #ffffff !important;
            color: #ffffff !important;
        }
        .stTextInput input, .stSelectbox div {
            background-color: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border-radius: 8px !important;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

local_css()

# ---------------- 3. STATE MANAGEMENT ----------------
if "page" not in st.session_state:
    st.session_state.page = 1
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "active_mode" not in st.session_state:
    st.session_state.active_mode = None
if "learning_level" not in st.session_state:
    st.session_state.learning_level = "Moderate"

# ---------------- 4. UTILITY FUNCTIONS ----------------
def daily_thought():
    thoughts = [
        "Education is the most powerful weapon which you can use to change the world.",
        "Learning never exhausts the mind.",
        "The beautiful thing about learning is nobody can take it away from you.",
        "Success is the sum of small efforts repeated daily.",
        "Knowledge is power."
    ]
    today = datetime.date.today().toordinal()
    return thoughts[today % len(thoughts)]

@st.cache_resource
def get_llm():
    return ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0.2)

@st.cache_resource
def process_pdf(_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(_file.getbuffer())
        path = tmp.name
    loader = PyPDFLoader(path)
    pages = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(pages)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma.from_documents(chunks, embeddings)

def speak_text(text):
    try:
        tts = gTTS(text=text[:500], lang="en")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tts.save(tmp.name)
            st.audio(tmp.name, autoplay=True)
    except:
        pass

def generate_quiz(vectorstore, llm, num, topic):
    docs = vectorstore.similarity_search(topic, k=5)
    context = "\n".join([d.page_content for d in docs])
    prompt = f"Generate {num} MCQ questions on topic '{topic}'. Format: Q1. Question? A. Option B. Option C. Option D. Option ANSWER: A\nContext: {context}"
    response = llm.invoke(prompt)
    raw = response.content.split("Q")
    return ["Q" + q.strip() for q in raw if "ANSWER:" in q]

llm = get_llm()

# ---------------- MAIN RAG APPLICATION (PAGE 5) ----------------
if st.session_state.page == 5:

    with st.sidebar:
        st.markdown("## 🎛 EduBUN Control Panel")
        uploaded_file = st.file_uploader("📂 Upload Syllabus (PDF)", type="pdf")
        if uploaded_file and "vectorstore" not in st.session_state:
            with st.spinner("Processing syllabus..."):
                st.session_state.vectorstore = process_pdf(uploaded_file)

        st.markdown("---")
        mode = st.radio("Select Mode", ["Ask Doubt", "MCQ Battle"])
        if st.button("Activate Mode"):
            st.session_state.active_mode = mode

        # ✅ NEW LEARNING LEVEL
        st.markdown("---")
        st.markdown("## 🎚 Learning Level")
        level_selection = st.selectbox("Select Depth", ["Simple", "Moderate", "Deep Dive"])
        st.session_state.learning_level = level_selection

        # ✅ STUDENT PROGRESS
        st.markdown("---")
        st.markdown("## 📊 Student Progress")
        total_quizzes = st.session_state.get("total_quizzes", 0)
        total_score = st.session_state.get("total_score", 0)
        if total_quizzes > 0:
            avg_score = total_score / total_quizzes
            st.write(f"Total Quizzes Taken: {total_quizzes}")
            st.write(f"Average Score: {round(avg_score, 2)}")
        else:
            st.write("No quizzes attempted yet.")

    if "vectorstore" not in st.session_state:
        st.warning("Upload syllabus to begin.")
    else:
        vectorstore = st.session_state.vectorstore

        if st.session_state.active_mode == "MCQ Battle":
            st.markdown("## ⚔ MCQ Battle")
            topic = st.text_input("Enter Topic")
            q_num = st.number_input("Number of Questions", 1, 20, 5)

            if st.button("Start Quiz"):
                st.session_state.quiz = {
                    "questions": generate_quiz(vectorstore, llm, q_num, topic),
                    "current_index": 0,
                    "score": 0,
                    "completed": False
                }

            if "quiz" in st.session_state and not st.session_state.quiz["completed"]:
                q = st.session_state.quiz
                idx = q["current_index"]

                if idx < len(q["questions"]):
                    parts = q["questions"][idx].split("ANSWER:")
                    st.markdown(parts[0])
                    choice = st.radio("Choose:", ["A", "B", "C", "D"], key=f"q_{idx}")

                    if st.button("Lock Answer"):
                        if choice.upper() == parts[1].strip().upper():
                            q["score"] += 10
                        else:
                            q["score"] -= 5
                        q["current_index"] += 1
                        st.rerun()
                else:
                    st.success(f"Final Score: {q['score']}")
                    st.markdown("## ✅ Correct Answers")

                    for i, question in enumerate(q["questions"]):
                        parts = question.split("ANSWER:")
                        correct_ans = parts[1].strip()
                        st.markdown(f"**Q{i+1} Correct Answer:** {correct_ans}")

                    q["completed"] = True
                    st.session_state.total_quizzes = st.session_state.get("total_quizzes", 0) + 1
                    st.session_state.total_score = st.session_state.get("total_score", 0) + q["score"]

        else:
            st.markdown("## 💬 Ask Your Doubt")

            if "messages" not in st.session_state:
                st.session_state.messages = []

            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

            text_prompt = st.chat_input("Ask your question...")

            if text_prompt:
                st.session_state.messages.append({"role": "user", "content": text_prompt})

                with st.chat_message("assistant"):
                    docs = vectorstore.similarity_search(text_prompt, k=3)
                    context = "\n".join([d.page_content for d in docs])

                    level = st.session_state.get("learning_level", "Moderate")

                    template = ChatPromptTemplate.from_template(
                        "You are an AI tutor. Explain in {level} level.\n\nContext:\n{context}\n\nQuestion:\n{question}"
                    )

                    response = (template | llm).invoke({
                        "context": context,
                        "question": text_prompt,
                        "level": level
                    })

                    st.markdown(response.content)
                    st.session_state.messages.append({"role": "assistant", "content": response.content})

                st.rerun()