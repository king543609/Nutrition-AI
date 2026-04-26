# 🧬 Nutrition-AI — AI-Powered Health & Vitality Advisor

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python"/>
  <img src="https://img.shields.io/badge/Streamlit-1.30%2B-red?style=flat-square&logo=streamlit"/>
  <img src="https://img.shields.io/badge/Google%20Gemini-Pro-4285F4?style=flat-square&logo=google"/>
  <img src="https://img.shields.io/badge/FAISS-Vector%20DB-orange?style=flat-square"/>
  <img src="https://img.shields.io/badge/LangChain-Orchestration-green?style=flat-square"/>
</p>

> **Nutrition-AI** — *Optimize your health with data-driven nutritional insights and professional guidelines.*

Nutrition-AI is a sophisticated AI-powered health advisor that simplifies complex nutritional data and clinical guidelines for everyday use. It uses a **Retrieval-Augmented Generation (RAG)** pipeline grounded strictly on official Indian nutritional databases (IFCT 2017), dietary guidelines (DGI 2024), and clinical manuals to deliver accurate, science-backed advice — presented through an engaging animated interface.

---

## ✨ Features

| Feature | Description |
|:---|:---|
| 🤖 **RAG Pipeline** | Answers strictly from indexed health & nutrition PDFs — zero hallucination |
| ⚡ **Streaming Responses** | Real-time token streaming via Gemini 1.5 Pro |
| 🦉 **Adaptive Lottie Owl** | Interactive character states (Idle / Thinking / Speaking) |
| 🎙️ **Voice Input (STT)** | State your health goals or dietary queries via microphone |
| 🔊 **Native Voice Output** | AI delivers responses with high-fidelity native audio synthesis |
| 🎨 **Premium Dark UI** | Modern aesthetics with glassmorphism, glowing gradients, and Google Fonts |
| 📋 **Health Export** | One-click generation of professional PDF Health Protocols |

---

## 📚 Knowledge Base (Clinical Documents)

| Document | Category |
|:---|:---|
| Indian Food Composition Tables (IFCT 2017) | Food Analytics |
| Dietary Guidelines for Indians (DGI 2024) | Nutritional Standards |
| 2018 Clinical Diet Manual | Medical Nutrition Therapy |
| IAAF Practical Guide to Nutrition | Sports Nutrition |
| Weight Loss Guidelines | Lifestyle Management |

---

## 🏗️ Project Structure

```
clgProjectNLP/
├── .streamlit/
│   └── config.toml         # Streamlit theme & server config
├── data/                   # Nutritional & Clinical PDF documents
│   ├── DGI_2024.pdf
│   ├── IFCT2017.pdf
│   └── ...
├── faiss_index/            # Generated vector database (gitignored)
├── src/
│   ├── config.py           # Centralised settings & API validation
│   ├── core/
│   │   └── rag_pipeline.py # LangChain RAG + streaming logic
│   ├── ui/
│   │   └── theme.py        # CSS, Lottie rendering, premium UI components
│   └── utils/
│       ├── audio_manager.py # STT + Gemini Native Audio utilities
│       └── pdf_generator.py # Consultation report generation (fpdf2)
├── app.py                  # Main Streamlit application
├── ingest.py               # PDF ingestion & FAISS indexing script
├── requirements.txt        # Python dependencies
├── .env                    # API keys (gitignored)
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python **3.10+**
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/app/apikey)
- MongoDB (optional, for session persistence)

### Step 1 — Clone the Repository
```bash
git clone https://github.com/your-username/Nutrition-AI.git
cd Nutrition-AI
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Configure Environment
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
> This processes the PDFs in the `data/` folder and creates the `faiss_index/`.

### Step 5 — Launch the App
```bash
streamlit run app.py
```

---

## 🔄 Application Flow

```
User Query (Text/Voice)
        │
        ▼
  Query Embedding (Google)
        │
        ▼
  FAISS Similarity Search  ←── Nutrition PDFs
        │
        ▼
  Context Retrieved (Relevant Chunks)
        │
        ▼
  Gemini 1.5 Pro (RAG)
        │
        ▼
  Streamed Health Insights + Voice
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|:---|:---|
| **LLM** | Google Gemini 1.5 Pro |
| **Embeddings** | Google Generative AI Embeddings |
| **Orchestration** | LangChain |
| **Vector Database** | FAISS |
| **Database** | MongoDB (Session Persistence) |
| **Frontend** | Streamlit |
| **Voice Processing** | SpeechRecognition & Gemini Native Audio |

---

## ⚠️ Disclaimer

> **Nutrition-AI** provides **general nutritional information only** and is **not a substitute** for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.

---

*Made with ❤️ for a healthier and more informed society.*
