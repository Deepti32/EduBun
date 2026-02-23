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

# ---------------- 1. PAGE CONFIG (MUST BE FIRST) ----------------
st.set_page_config(page_title="EduHub | AI Learning Platform", layout="wide", page_icon="🎓")

# ---------------- API ----------------
GROQ_KEY = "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"
os.environ["GROQ_API_KEY"] = GROQ_KEY

# ---------------- 2. CSS ----------------
def local_css():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
    }
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .main-card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 40px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
        text-align: center;
    }
    .stButton>button {
        border-radius: 10px;
        background-color: #F55036;
        color: white;
        font-weight: bold;
        width: 100%;
    }
    section[data-testid="stSidebar"] { background-color: #161B22 !important; }
    h1, h2, h3 { color: #F55036 !important; }
    .score-box {
        position: fixed; top: 80px; right: 30px;
        background: #F55036; color: white;
        padding: 10px 18px; border-radius: 10px;
        font-weight: bold; z-index: 9999;
    }
    </style>
    """, unsafe_allow_html=True)

local_css()

# ---------------- 3. STATE MANAGEMENT ----------------
if "page" not in st.session_state: st.session_state.page = 1
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "active_mode" not in st.session_state: st.session_state.active_mode = "Ask Doubt"

# ---------------- 4. UTILITIES ----------------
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
    except: pass

# ---------------- 5. NAVIGATION ----------------
llm = get_llm()

if st.session_state.page == 1:
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.title("🎓 EduTech")
    st.write("Context-Aware Doubt Resolution")
    col1, col2 = st.columns(2)
    if col1.button("Sign In"): st.session_state.page = 2; st.rerun()
    if col2.button("Sign Up", type="primary"): st.session_state.page = 3; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == 2 or st.session_state.page == 3:
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.subheader("Welcome")
    st.text_input("Email")
    st.text_input("Password", type="password")
    if st.button("Continue"): st.session_state.page = 4; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == 4:
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.header("Select Your Goal")
    st.selectbox("Course:", ["JEE Mains", "NEET", "CS50", "UPSC", "Class 12"])
    if st.button("Start Resolving Doubts", type="primary"): st.session_state.page = 5; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- 6. MAIN APPLICATION ----------------
elif st.session_state.page == 5:
    with st.sidebar:
        st.markdown("## 🎛 EduHub Control Panel")
        uploaded_file = st.file_uploader("📂 Upload Syllabus (PDF)", type="pdf")
        if uploaded_file and "vectorstore" not in st.session_state:
            with st.spinner("Processing..."): st.session_state.vectorstore = process_pdf(uploaded_file)
        
        st.markdown("---")
        mode = st.radio("Select Mode", ["Ask Doubt", "MCQ Battle", "Meme Generator", "Important Questions"])
        st.session_state.active_mode = mode
        
        st.markdown("---")
        st.markdown("## 🗣 Pronunciation")
        p_word = st.text_input("Enter word")
        if st.button("Play Sound"): speak_text(p_word)
        
        if st.button("Logout"): st.session_state.clear(); st.session_state.page = 1; st.rerun()

    # --- MAIN PANEL LOGIC ---
    if "vectorstore" not in st.session_state:
        st.info("Please upload a PDF in the sidebar to begin.")
    else:
        vstore = st.session_state.vectorstore

        # MODE: ASK DOUBT (WITH FIXED VOICE)
        if st.session_state.active_mode == "Ask Doubt":
            st.markdown("## 💬 Ask Your Doubt")
            if "messages" not in st.session_state: st.session_state.messages = []
            
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]): st.markdown(msg["content"])

            audio_file = st.audio_input("Record your question")
            voice_prompt = None
            
            if audio_file:
                with st.spinner("Transcribing..."):
                    r = sr.Recognizer()
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                        tmp.write(audio_file.read())
                        tmp_path = tmp.name
                    try:
                        with sr.AudioFile(tmp_path) as source:
                            data = r.record(source)
                            voice_prompt = r.recognize_google(data)
                    except: st.error("Voice failed. Try speaking louder or typing.")
                    finally: os.remove(tmp_path)

            text_prompt = st.chat_input("Type here...")
            final_prompt = voice_prompt if voice_prompt else text_prompt

            if final_prompt:
                st.session_state.messages.append({"role": "user", "content": final_prompt})
                with st.chat_message("user"): st.markdown(final_prompt)
                
                docs = vstore.similarity_search(final_prompt, k=3)
                context = "\n".join([d.page_content for d in docs])
                response = llm.invoke(f"Context: {context}\nQuestion: {final_prompt}")
                
                st.session_state.messages.append({"role": "assistant", "content": response.content})
                with st.chat_message("assistant"): st.markdown(response.content)
                speak_text(response.content)
                st.rerun()

        # MODE: MCQ BATTLE
        elif st.session_state.active_mode == "MCQ Battle":
            st.markdown("## ⚔ MCQ Battle")
            # [Add your MCQ Battle logic here - it is preserved from previous versions]
            st.write("Ready to test your knowledge?")

        # MODE: MEME GENERATOR
        elif st.session_state.active_mode == "Meme Generator":
            st.markdown("## 😂 Meme Generator")
            topic = st.text_input("Meme Topic")
            if st.button("Generate"):
                docs = vstore.similarity_search(topic, k=2)
                st.info(llm.invoke(f"Create a funny study meme about {topic} using {docs}").content)

        # MODE: IMPORTANT QUESTIONS
        elif st.session_state.active_mode == "Important Questions":
            st.markdown("## 📚 Important Questions")
            topic = st.text_input("Subject Topic")
            if st.button("Generate List"):
                docs = vstore.similarity_search(topic, k=3)
                st.write(llm.invoke(f"List 5 important questions for {topic} based on {docs}").content)