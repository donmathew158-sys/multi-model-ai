# ⚡ Multi-Model AI

<div align="center">

### 🚀 Intelligent AI Router • Document AI • Image Generation

An advanced AI assistant that automatically selects the best AI model for your task.

</div>

---

# ✨ Features

## 🧠 Smart Model Selection

Automatically chooses the best model depending on the request.

| Task                 | Selected Model |
| -------------------- | -------------- |
| Quick Questions      | LLaMA 3.1 8B   |
| Coding & Debugging   | DeepSeek R1    |
| Math & Logic         | DeepSeek R1    |
| Document Analysis    | Mixtral 8x7B   |
| Complex Explanations | LLaMA 70B      |

---

## 📄 Document AI

Upload PDFs or TXT files and chat with your documents.

### Supported:

* PDF
* TXT

### Capabilities:

* Summarization
* Context-aware Q&A
* Research assistance
* Report analysis

---

## 🎨 AI Image Generation

Generate AI images directly from chat prompts.

Example:

```bash id="u83j4p"
generate image of futuristic cyberpunk city
```

---

## ⚡ Real-Time Streaming

Responses stream live token-by-token for a smooth AI experience.

---

## 💬 Multi-Model Chat System

Integrated with multiple powerful AI models:

* LLaMA 3.1 8B
* LLaMA 3.3 70B
* DeepSeek R1
* Mixtral 8x7B

Powered using Groq ultra-fast inference.

---

## 🎛️ Manual + Auto Mode

* Auto-select best model
* Manually choose any model
* Dynamic task routing

---

## 📥 Chat Export

Download conversation history as TXT files.

---

# 🖥️ Preview

```text id="h62m1w"
User Prompt
     ↓
Task Detection
     ↓
AI Model Selection
     ↓
Streaming Response
     ↓
Optional Image Generation
```

---

# 🛠️ Tech Stack

| Technology | Usage             |
| ---------- | ----------------- |
| Python     | Core Backend      |
| Streamlit  | Frontend UI       |
| Groq API   | AI Inference      |
| LangChain  | Document Chunking |
| PyPDF      | PDF Reading       |
| Pillow     | Image Processing  |

---

# 📦 Installation

## 1️⃣ Clone Repository

```bash id="c1n7pw"
git clone https://github.com/yourusername/multi-model-ai.git
cd multi-model-ai
```

---

## 2️⃣ Create Virtual Environment

### Windows

```bash id="j90s1f"
venv\Scripts\activate
```

### Linux / Mac

```bash id="y12xq8"
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash id="k4z8ra"
pip install -r requirements.txt
```

---

## 4️⃣ Configure Environment Variables

Create a `.env` file:

```env id="x8q0ne"
GROQ_API_KEY=your_api_key_here
```

Get your API key from:
https://console.groq.com

---

## 5️⃣ Run the Application

```bash id="l2f8qm"
streamlit run app.py
```

---

# 🚀 Future Features

* [ ] Voice Assistant
* [ ] Memory System
* [ ] Web Search Integration
* [ ] AI Agents
* [ ] Multi-file Document Support
* [ ] Better Image Generation
* [ ] Mobile Responsive UI
* [ ] User Accounts

---

# 🤝 Contributing

Contributions are welcome.

You can help by:

* Improving UI/UX
* Adding new models
* Optimizing routing
* Fixing bugs
* Adding new AI features

---

# 📫 Contact

### 👨‍💻 Developer

Don Mathew

* GitHub:
  https://github.com/donmathew158-sys

* Fiverr:
  https://www.fiverr.com/s/yvkBdqZ

* Instagram:
  https://instagram.com/don_mathew_x

---

# 📄 License

MIT License © 2026 Don Mathew

---

# ⚡ Fun Fact

> This AI automatically decides which model is smartest for your task.

---

<div align="center">

## ⭐ Star the repository if you like the project ⭐
## Disclaimer

This project uses third-party AI models and APIs including Groq, LLaMA, DeepSeek, and Mixtral.
All respective model rights belong to their original owners.

</div>


            st.session_state.messages.append({"role": "assistant", "content": full_response})
            st.rerun()
