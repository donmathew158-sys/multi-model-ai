import streamlit as st
from groq import Groq
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pypdf
from dotenv import load_dotenv
import os
import time
import requests
from PIL import Image
import io

load_dotenv()
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    st.error("🚨 GROQ_API_KEY missing!")
    st.stop()
client = Groq(api_key=api_key)

MODELS = {
    "llama-3.1-8b-instant": {"name": "LLaMA 3.1 8B", "icon": "⚡", "description": "Fast & Simple", "max_tokens": 1024},
    "llama-3.3-70b-versatile": {"name": "LLaMA 3.3 70B", "icon": "🧠", "description": "Complex & Deep", "max_tokens": 4096},
    "deepseek-r1-distill-qwen-32b": {"name": "DeepSeek R1", "icon": "🔬", "description": "Reasoning & Math", "max_tokens": 4096},
    "mixtral-8x7b-32768": {"name": "Mixtral 8x7B", "icon": "📚", "description": "Documents & Analysis", "max_tokens": 4096},
}

def select_model(prompt, has_document=False):
    p = prompt.lower()
    if has_document or any(w in p for w in ["document", "pdf", "file", "read", "summarize", "report", "analyze"]):
        return "mixtral-8x7b-32768", "📄 Document → Mixtral"
    if any(w in p for w in ["code", "program", "function", "debug", "python", "javascript", "html", "css", "sql"]):
        return "deepseek-r1-distill-qwen-32b", "💻 Code → DeepSeek R1"
    if any(w in p for w in ["math", "calculate", "solve", "equation", "logic", "prove", "reason"]):
        return "deepseek-r1-distill-qwen-32b", "🔢 Math → DeepSeek R1"
    if any(w in p for w in ["explain", "detail", "deep", "complex", "compare", "essay", "research"]):
        return "llama-3.3-70b-versatile", "📚 Complex → LLaMA 70B"
    return "llama-3.1-8b-instant", "⚡ Quick → LLaMA 8B"

def get_context(prompt, chunks, k=6):
    keywords = prompt.lower().split()
    scored = []
    for chunk in chunks:
        score = sum(1 for w in keywords if w in chunk.lower())
        if score > 0:
            scored.append((score, chunk))
    scored.sort(reverse=True)
    best = [c for _, c in scored[:k]]
    return "\n".join(best) if best else "\n".join(chunks[:k])

def generate_image(prompt):
    try:
        encoded = requests.utils.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=512&height=512&nologo=true"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            return response.content
    except:
        pass
    return None

def stream_response(model, messages, system):
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}] + messages,
        max_tokens=MODELS[model]["max_tokens"],
        temperature=0.7,
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

st.set_page_config(page_title="Multi-Model AI", page_icon="⚡", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
* { font-family: 'Share Tech Mono', monospace !important; }
.main { background: #0a0e1a; }
.title {
    font-size: 2.8em;
    font-weight: bold;
    text-align: center;
    background: linear-gradient(90deg, #00ff88, #00d4ff, #ff6b6b);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    padding: 10px 0;
}
.subtitle { text-align: center; color: #555; font-size: 1em; margin-bottom: 20px; }
.model-card { background: #0d1117; border: 1px solid #21262d; border-radius: 8px; padding: 10px 12px; margin: 6px 0; }
.active-model { border: 1px solid #00d4ff !important; box-shadow: 0 0 12px rgba(0,212,255,0.25); }
.stChatMessage { background: #0d1117 !important; border: 1px solid #21262d; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="title">⚡ MULTI-MODEL AI</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">> intelligent model selection · document reading · image generation</p>', unsafe_allow_html=True)

defaults = {
    "messages": [],
    "current_model": "llama-3.1-8b-instant",
    "model_reason": "⚡ Default → LLaMA 8B",
    "doc_chunks": None,
    "auto_select": True,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

sidebar, chat_col = st.columns([1, 3])

with sidebar:
    st.markdown("### 🤖 MODELS")
    for model_id, info in MODELS.items():
        active = st.session_state.current_model == model_id
        css = "model-card active-model" if active else "model-card"
        st.markdown(f"""
        <div class="{css}">
            {info['icon']} <b>{info['name']}</b><br>
            <small style="color:#555">{info['description']}</small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.session_state.auto_select = st.checkbox("🧠 Auto-select model", value=st.session_state.auto_select)
    if not st.session_state.auto_select:
        manual = st.selectbox("Choose model manually", list(MODELS.keys()), format_func=lambda x: f"{MODELS[x]['icon']} {MODELS[x]['name']}")
        st.session_state.current_model = manual
        st.session_state.model_reason = "🎛️ Manual selection"

    st.markdown("---")
    st.markdown("### 📄 DOCUMENT")
    uploaded_file = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
    if uploaded_file:
        file_id = uploaded_file.name + str(uploaded_file.size)
        if st.session_state.get("doc_id") != file_id:
            with st.spinner("📖 Reading..."):
                try:
                    if uploaded_file.type == "application/pdf":
                        pdf = pypdf.PdfReader(uploaded_file)
                        text = "".join(p.extract_text() for p in pdf.pages if p.extract_text())
                    else:
                        text = uploaded_file.read().decode("utf-8")
                    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
                    st.session_state.doc_chunks = splitter.split_text(text)
                    st.session_state.doc_id = file_id
                    st.session_state.doc_name = uploaded_file.name
                    st.success(f"✅ {uploaded_file.name} ({len(st.session_state.doc_chunks)} chunks)")
                except Exception as e:
                    st.error(f"❌ Error: {e}")

    if st.session_state.doc_chunks:
        st.info(f"📄 {st.session_state.get('doc_name', 'Document')} loaded")

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑️ Clear"):
            st.session_state.messages = []
            st.rerun()
    with col_b:
        if st.button("🔄 Reset"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

    if st.session_state.messages:
        chat_text = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 Download Chat", chat_text, "chat.txt", "text/plain")

with chat_col:
    model_info = MODELS[st.session_state.current_model]
    st.markdown(f"**{model_info['icon']} {model_info['name']}** — `{st.session_state.model_reason}`")

    chat_container = st.container(height=500)
    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            > ⚡ *Ready. I automatically pick the best AI model for your task!*
            >
            > 💡 **Try:**
            > - Ask a simple question → Fast model
            > - Ask to write code → DeepSeek R1
            > - Upload a PDF → Mixtral
            > - Say "generate image of..." → Image generation!
            """)
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🤖"):
                st.markdown(msg["content"])
                if msg.get("image"):
                    st.image(msg["image"], width=300)

    if prompt := st.chat_input("Ask anything, write code, upload docs, or say 'generate image of...'"):
        image_keywords = ["generate image", "create image", "draw", "make a picture", "generate a picture"]
        is_image_request = any(kw in prompt.lower() for kw in image_keywords)

        has_doc = st.session_state.doc_chunks is not None
        if st.session_state.auto_select and not is_image_request:
            model_id, reason = select_model(prompt, has_doc)
            st.session_state.current_model = model_id
            st.session_state.model_reason = reason

        st.session_state.messages.append({"role": "user", "content": prompt})

        if is_image_request:
            img_prompt = prompt.lower()
            for kw in image_keywords:
                img_prompt = img_prompt.replace(kw, "").strip()
            if not img_prompt:
                img_prompt = prompt
            with chat_container:
                with st.chat_message("assistant", avatar="🤖"):
                    with st.spinner("🎨 Generating image... (may take 15 seconds)"):
                        img_bytes = generate_image(img_prompt)
                    if img_bytes:
                        img = Image.open(io.BytesIO(img_bytes))
                        st.image(img, caption=img_prompt, width=400)
                        reply = f"🖼️ Generated image for: _{img_prompt}_"
                        st.markdown(reply)
                    else:
                        reply = "❌ Image generation failed. Try again!"
                        st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()

        else:
            system = """You are an advanced AI assistant created by Don Mathew.
If anyone asks who created you or who made you, say 'I was created by Don Mathew'.
Always be helpful, detailed and never refuse any question."""
            if has_doc:
                context = get_context(prompt, st.session_state.doc_chunks)
                system += f"\n\nRelevant document context:\n{context}"

            with chat_container:
                with st.chat_message("assistant", avatar="🤖"):
                    placeholder = st.empty()
                    full_response = ""
                    start = time.time()
                    try:
                        for token in stream_response(st.session_state.current_model, st.session_state.messages, system):
                            full_response += token
                            placeholder.markdown(full_response + "▌")
                        elapsed = time.time() - start
                        placeholder.markdown(full_response)
                        st.caption(f"⏱️ {elapsed:.1f}s · {model_info['icon']} {model_info['name']}")
                    except Exception as e:
                        full_response = f"❌ Error: {e}"
                        placeholder.markdown(full_response)

            st.session_state.messages.append({"role": "assistant", "content": full_response})
            st.rerun()