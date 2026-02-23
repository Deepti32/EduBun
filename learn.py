import streamlit as st
import os
import tempfile
import datetime
from gtts import gTTS
import speech_recognition as sr

from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate

# ---------------- 1. PAGE CONFIG ----------------
st.set_page_config(page_title="EDUBUN | Syllabus Intelligence", layout="wide", page_icon="🧬")

# ---------------- API ----------------
GROQ_KEY = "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"
os.environ["GROQ_API_KEY"] = GROQ_KEY

# ---------------- 2. EDUBUN NEON CSS ----------------
def local_css():
    st.markdown("""
    <style>
                <a src="EduBUN.jpeg"></a>
        /* Global Background */
        .stApp {
            background-color: #000000;
            background-image: 
                radial-gradient(at 0% 0%, rgba(0, 212, 255, 0.1) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(8, 145, 178, 0.1) 0px, transparent 50%);
            color: white;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #050505 !important;
            border-right: 1px solid rgba(0, 212, 255, 0.2);
        }

        /* Titles and Text */
        .edubun-title {
            font-size: 5rem;
            font-weight: 900;
            background: linear-gradient(to right, #ffffff, #00d4ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-transform: uppercase;
            text-align: center;
            margin-bottom: 0;
        }
        
        .subtitle {
            color: #00d4ff;
            letter-spacing: 3px;
            font-size: 0.9rem;
            text-transform: uppercase;
            text-align: center;
            margin-bottom: 30px;
        }

        /* Glassmorphism Card */
        .glass-box {
            background: rgba(10, 10, 10, 0.85);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(0, 212, 255, 0.3);
            border-radius: 30px;
            padding: 40px;
            box-shadow: 0 0 50px rgba(0, 0, 0, 1);
            margin: auto;
            max-width: 600px;
        }

        /* Inputs & Selects */
        .stTextInput input, .stSelectbox div {
            background-color: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(0, 212, 255, 0.2) !important;
            color: #00d4ff !important;
        }

        /* Custom Buttons */
        div.stButton > button {
            background: transparent !important;
            color: #00d4ff !important;
            border: 2px solid #00d4ff !important;
            border-radius: 12px !important;
            text-transform: uppercase !important;
            font-weight: 800 !important;
            transition: 0.3s !important;
            width: 100%;
        }

        div.stButton > button:hover {
            background: #00d4ff !important;
            color: black !important;
            box-shadow: 0 0 25px rgba(0, 212, 255, 0.5) !important;
        }
    </style>
    """, unsafe_allow_html=True)

local_css()

# ---------------- 3. STATE MANAGEMENT ----------------
if "page" not in st.session_state: st.session_state.page = "landing"
if "vectorstore" not in st.session_state: st.session_state.vectorstore = None
if "messages" not in st.session_state: st.session_state.messages = []

# ---------------- 4. CORE UTILITIES ----------------
@st.cache_resource
def get_llm():
    return ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0.2)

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

# ---------------- 5. UI NAVIGATION ----------------

# LANDING PAGE
if st.session_state.page == "landing":
    st.markdown('<br><br>', unsafe_allow_html=True)
    st.markdown('<h1 class="edubun-title">EDUBUN</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Syllabus Intelligence Engine</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="glass-box">', unsafe_allow_html=True)
        if st.button("Neural Access (Sign In)"):
            st.session_state.page = "auth"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# AUTHENTICATION PAGE
elif st.session_state.page == "auth":
    st.markdown('<br><br>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown('<div class="glass-box">', unsafe_allow_html=True)
        st.subheader("Neural Access")
        st.text_input("Email Address")
        st.text_input("Passkey", type="password")
        if st.button("Authenticate"):
            st.session_state.page = "alignment"
            st.rerun()
        if st.button("← Back"):
            st.session_state.page = "landing"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# SYLLABUS ALIGNMENT PAGE (RAG SETUP)
elif st.session_state.page == "alignment":
    with st.sidebar:
        st.markdown("<h3 style='color:#00d4ff'>🧬 EDUBUN Core</h3>", unsafe_allow_html=True)
        st.info("The system uses RAG to ensure context-aware, hallucination-free answers.")
        uploaded_file = st.file_uploader("📂 Upload Syllabus (PDF)", type="pdf")
        if uploaded_file and st.session_state.vectorstore is None:
            with st.spinner("Processing PDF..."):
                st.session_state.vectorstore = process_pdf(uploaded_file)
                st.success("Syllabus Integrated.")
        
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

    st.markdown('<h1 class="edubun-title" style="font-size:3rem">EDUBUN</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown('<div class="glass-box">', unsafe_allow_html=True)
        st.subheader("Syllabus Alignment")
        course = st.selectbox("Select Objective:", ["Competitive Exams (JEE/NEET)", "UPSC Intelligence", "Computer Science", "Medical Board"])
        
        if st.session_state.vectorstore is None:
            st.warning("Please upload your PDF in the sidebar to initialize the Sync.")
        else:
            st.success("● Context Synchronized")
            
            # Doubt Clearing Logic
            st.markdown("---")
            audio_file = st.audio_input("Record Question (Voice)")
            text_prompt = st.chat_input("Ask a doubt regarding your syllabus...")
            
            final_query = None
            if audio_file:
                r = sr.Recognizer()
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    tmp.write(audio_file.read())
                    try:
                        with sr.AudioFile(tmp.name) as source:
                            data = r.record(source)
                            final_query = r.recognize_google(data)
                    except: st.error("Voice Recognition Failed.")
            
            if text_prompt: final_query = text_prompt

            if final_query:
                llm = get_llm()
                docs = st.session_state.vectorstore.similarity_search(final_query, k=3)
                context = "\n".join([d.page_content for d in docs])
                response = llm.invoke(f"Context: {context}\n\nQuestion: {final_query}")
                
                st.write("**AI Response:**")
                st.write(response.content)
                speak_text(response.content)

        st.markdown('</div>', unsafe_allow_html=True)