# ==========================================
# 🔥 AI STUDY WEB APP (DEPLOYABLE VERSION)
# ==========================================

import streamlit as st
import fitz
from pptx import Presentation
from docx import Document
import matplotlib.pyplot as plt
import re
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# ==========================================
# 🔐 OPENAI (OPTIONAL)
# ==========================================

USE_AI = False
try:
    from openai import OpenAI
    if os.getenv("OPENAI_API_KEY"):
        client = OpenAI()
        USE_AI = True
except:
    pass

# ==========================================
# 📄 FILE READERS
# ==========================================

def read_pdf(file):
    text = ""
    pdf = fitz.open(stream=file.read(), filetype="pdf")
    for page in pdf:
        text += page.get_text()
    return text

def read_ppt(file):
    text = ""
    prs = Presentation(file)
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text

def read_docx(file):
    return "\n".join([p.text for p in Document(file).paragraphs])

def read_txt(file):
    return file.read().decode("utf-8")

# ==========================================
# 🧠 TEXT PROCESSING
# ==========================================

def split_text(text):
    return [c for c in text.split(".") if len(c) > 40]

def extract_topics(text):
    words = re.findall(r'\b[A-Z][a-zA-Z]{4,}\b', text)
    return list(set(words))[:10]

# ==========================================
# 💬 CHATBOT
# ==========================================

def get_answer(question, chunks):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(chunks + [question])

    sim = cosine_similarity(vectors[-1], vectors[:-1])
    idx = sim[0].argsort()[-3:]

    context = " ".join([chunks[i] for i in idx])

    if USE_AI:
        try:
            res = client.chat.completions.create(
                model="gpt-5-mini",
                messages=[{
                    "role": "user",
                    "content": f"Answer clearly:\n{context}\nQ:{question}"
                }]
            )
            return res.choices[0].message.content
        except:
            pass

    return "📌 " + context

# ==========================================
# 🔍 HIGHLIGHT
# ==========================================

def highlight_answer(question, chunks):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(chunks + [question])
    idx = cosine_similarity(vectors[-1], vectors[:-1]).argmax()

    return chunks[idx]

# ==========================================
# 🗺 MINDMAP
# ==========================================

def create_mindmap(topics):
    fig, ax = plt.subplots(figsize=(8,6))

    root = topics[0] if topics else "Topic"

    ax.text(0.5, 0.9, root, ha='center',
            bbox=dict(boxstyle="round", fc="lightblue"))

    for i, t in enumerate(topics[1:]):
        x = 0.1 + i * (0.8/len(topics))
        ax.text(x, 0.6, t, ha='center',
                bbox=dict(boxstyle="round", fc="lightgreen"))

        ax.annotate("", xy=(0.5, 0.85), xytext=(x, 0.65),
                    arrowprops=dict(arrowstyle="->"))

    ax.axis('off')
    plt.savefig("mindmap.png")
    plt.close()

    return "mindmap.png"

# ==========================================
# 📝 QUIZ
# ==========================================

def generate_quiz(text):
    sents = [s for s in text.split(".") if len(s) > 40]
    return [f"What is: {s[:40]}?" for s in sents[:5]]

# ==========================================
# 📤 EXPORT
# ==========================================

def export_pdf(content):
    doc = SimpleDocTemplate("notes.pdf")
    styles = getSampleStyleSheet()
    doc.build([Paragraph(content, styles["Normal"])])
    return "notes.pdf"

# ==========================================
# 🎨 UI
# ==========================================

st.set_page_config(page_title="AI Study Web", layout="wide")
st.title("🔥 AI Study Assistant")

file = st.file_uploader("Upload file", type=["pdf","pptx","docx","txt"])
days = st.number_input("Study Days",1,30,3)

if file:

    if file.name.endswith(".pdf"):
        text = read_pdf(file)
    elif file.name.endswith(".pptx"):
        text = read_ppt(file)
    elif file.name.endswith(".docx"):
        text = read_docx(file)
    else:
        text = read_txt(file)

    chunks = split_text(text)
    st.session_state["chunks"] = chunks

    st.subheader("📄 Preview")
    st.write(text[:1000])

    # Mindmap
    topics = extract_topics(text)
    mind = create_mindmap(topics)
    st.image(mind)

    # Quiz
    st.subheader("📝 Quiz")
    for q in generate_quiz(text):
        st.write("❓", q)

    # Chat
    st.subheader("💬 Chat")

    if "chat" not in st.session_state:
        st.session_state.chat = []

    q = st.text_input("Ask question")

    if q:
        ans = get_answer(q, chunks)
        st.session_state.chat.append((q, ans))

    for q,a in st.session_state.chat:
        st.markdown(f"**You:** {q}")
        st.markdown(f"**AI:** {a}")

    # Highlight
    if st.button("🔍 Highlight Answer"):
        st.write(highlight_answer(q, chunks))

    # Export
    if st.button("📄 Download PDF"):
        f = export_pdf(text[:2000])
        with open(f,"rb") as file:
            st.download_button("Download",file,"notes.pdf")
# streamlit run "c:\Users\karun\Downloads\generate_image\python notes_generator with diagram.py"