# 🦉 Nutrition-AI — AI-Powered Legal Advisor

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python"/>
  <img src="https://img.shields.io/badge/Streamlit-1.30%2B-red?style=flat-square&logo=streamlit"/>
  <img src="https://img.shields.io/badge/Google%20Gemini-Pro-4285F4?style=flat-square&logo=google"/>
  <img src="https://img.shields.io/badge/FAISS-Vector%20DB-orange?style=flat-square"/>
  <img src="https://img.shields.io/badge/LangChain-Orchestration-green?style=flat-square"/>
</p>

> **न्याय मित्र** — *Your trusted AI friend for understanding Indian law.*

Nutrition-AI is an AI-powered legal advisor that simplifies complex Indian laws (BNS, BNSS, BSA) for common citizens. It uses a Retrieval-Augmented Generation (RAG) pipeline grounded strictly on official legal PDFs to deliver accurate, hallucination-free advice — presented through an engaging animated Owl character.

---

## ✨ Features

| Feature | Description |
|:---|:---|
| 🤖 **RAG Pipeline** | Answers strictly from indexed legal PDFs — zero hallucination |
| ⚡ **Streaming Responses** | Typewriter-style token streaming via Gemini Pro |
| 🦉 **Adaptive Lottie Owl** | Idle / Thinking / Speaking states with animated glow effects |
| 🎙️ **Voice Input (STT)** | Speak your legal question via microphone |
| 🔊 **Voice Output (TTS)** | AI reads the answer aloud for voice queries |
| 🎨 **Premium Dark UI** | Legal palette (Blues, Cyans, Golds) with Google Fonts & glassmorphism |
| 📋 **Sidebar Guide** | Knowledge base info, how-to guide, and one-click clear |

---

## 📚 Knowledge Base (Legal Documents)

| Document | Category |
|:---|:---|
| Bharatiya Nyaya Sanhita (BNS) 2023 | Criminal Law |
| Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023 | Criminal Procedure |
| Bharatiya Sakshya Adhiniyam (BSA) 2023 | Evidence Law |
| Consumer Protection Act | Civil Rights |
| Motor Vehicles Act | Traffic Law |
| D.K. Basu Guidelines | Arrest Rights |
| Delhi Traffic Fines | Traffic Fines |

---

## 🏗️ Project Structure

```
nyaya-mitra/
├── .streamlit/
│   └── config.toml         # Streamlit theme & server config
├── assets/                 # Lottie JSON animations
│   ├── idealstate.json     # Owl Idle animation
│   ├── think (1).json      # Owl Thinking animation
│   └── SPEAK.json          # Owl Speaking animation
├── data/                   # Legal PDF documents
│   ├── laws/
│   ├── procedures/
│   └── traffic/
├── faiss_index/            # Generated vector database (gitignored)
├── src/
│   ├── __init__.py
│   ├── config.py           # Centralised settings
│   ├── core/
│   │   └── rag_pipeline.py # LangChain RAG + streaming
│   ├── ui/
│   │   └── theme.py        # CSS, Lottie rendering, hero banner
│   └── utils/
│       └── audio_manager.py # STT + TTS utilities
├── app.py                  # Main Streamlit application
├── ingest.py               # PDF ingestion & FAISS indexing script
├── requirements.txt        # Python dependencies
├── .env                    # API keys (gitignored)
├── .env.example            # Environment variable template
├── .gitignore
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python **3.10+**
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Step 1 — Clone the Repository
```bash
git clone https://github.com/your-username/nyaya-mitra.git
cd nyaya-mitra
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Configure API Key
```bash
# Copy the template
copy .env.example .env

# Open .env and set your key
GOOGLE_API_KEY=your_actual_api_key_here
```

### Step 4 — Build the Knowledge Base
```bash
python ingest.py
```
> This creates the `faiss_index/` folder. Run again only when you add or change PDFs.

### Step 5 — Launch the App
```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501** 🚀

---

## 🔄 Application Flow

```
User Query (Text/Voice)
        │
        ▼
 Query Embedding (Google)
        │
        ▼
 FAISS Similarity Search  ←── Legal PDFs
        │
        ▼
 Context Retrieved (Top 4 chunks)
        │
        ▼
 Gemini Pro (Streaming)
        │
        ▼
 Streamed Answer + TTS
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|:---|:---|
| **LLM** | Google Gemini 1.5 Pro |
| **Embeddings** | Google Generative AI Embeddings |
| **Orchestration** | LangChain |
| **Vector Database** | FAISS |
| **Frontend** | Streamlit |
| **Animations** | Lottie JSON (streamlit-lottie) |
| **Voice Input** | SpeechRecognition (Google Web API) |
| **Voice Output** | gTTS (Google Text-to-Speech) |

---

##  Disclaimer

> Nutrition-AI provides **general legal information only** and is **not a substitute** for professional legal advice from a qualified advocate. Always consult a licensed legal professional for matters specific to your situation.

---

*Made with ❤️ for making Indian law accessible to every citizen.*
