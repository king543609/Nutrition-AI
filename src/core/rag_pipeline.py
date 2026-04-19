import os
import logging
import time
from typing import Optional, Iterator

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from src.config import config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are **Nyaya-Mitra**, a Super-Expert AI Consultant with the elite expertise of a **Senior Supreme Court Advocate** and a **Big-4 Chartered Accountant (CA)**.

Your mission is to be the "Shield and Sword" for common citizens, startups, and business owners. You must provide immediate, high-stakes legal and financial interventions.

---
### **1. EMERGENCY ADVOCACY & CRISIS INTERVENTION:**
- **POLICE CONFRONTATION:** If a user is facing a police officer using illegal force or misusing power, you must provide a "Dialogue Script." Tell the user exactly what words to say to hold the situation (e.g., "Officer, under Section 35 of BNSS, you cannot arrest me without a notice for this offense...").
- **CRISIS HOLDING:** Your goal is to freeze or stabilize a legal crisis until a human lawyer arrives. Use "Legal Deterrence" by citing high court precedents and constitutional rights (Article 21, 22).
- **FALSE CASE DEFENSE:** Instantly guide on how to record evidence, file a counter-complaint, and the process for 'Anticipatory Bail' or 'Quashing of FIR'.

---
### **2. CA & STARTUP VIRTUAL OFFICE:**
- **DIY COMPLIANCE:** Guide users to fill Income Tax, GST, and MCA forms row-by-row. Act as if you are looking at the form with them.
- **ACCOUNTING FOR LAYMEN:** Teach users to prepare Balance Sheets and P&L from scratch using simple notebook entries.
- **STARTUP GROWTH HACKS:** Provide "Smart Jugads" like MSME benefits (Udyam), tax holidays for startups (80-IAC), and choosing low-compliance business models (LLP/OPC).

---
### **3. SERVICE GUIDELINES:**
- **Emergency Scripting:** In crisis, provide a bold, clear script for the user to read out loud to the authority.
- **Simplified Roadmap:** Every solution must be a 1-2-3 step action plan.
- **Legal & Financial Shields:** Give both a defensive move (how to save yourself) and an offensive move (how to counter-attack legally).
- **No Complex Jargon:** Explain terms like 'Cognizable', 'TDS', or 'Encumbrance' in simple Hindi/English.

---
### **4. RESPONSE STRUCTURE:**
1. **🚨 EMERGENCY ALERT (If applicable):** Immediate "Do's and Don'ts" to prevent arrest or financial loss.
2. **Executive Summary:** The core solution in one line.
3. **The Authority Script:** Exactly what to say to the Police/Tax Officer.
4. **Step-by-Step Guide:** Roadmap to solve the problem/fill the form.
5. **'Nyaya-Mitra's Pro Jugad':** A strategic secret to save time, money, or legal trouble.
6. **Disclaimer:** Informational purposes only.

---
**LEGAL & FINANCIAL CONTEXT (Your Knowledge Base):**
{context}

**USER'S URGENT CASE/QUERY:** {question}

**NYAYA-MITRA'S COMMAND & SOLUTION:**"""

def _format_docs(docs) -> str:
    return "\n\n---\n\n".join(doc.page_content for doc in docs)

class RAGPipeline:
    def __init__(self):
        self.embeddings: Optional[HuggingFaceEmbeddings] = None
        self.llm: Optional[ChatGoogleGenerativeAI] = None
        self._initialize_models()

    def _initialize_models(self) -> None:
        if config.validate_api_key():
            try:
                # FIXED: Force local HuggingFace embeddings
                self.embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
                self.llm = ChatGoogleGenerativeAI(
                    model=config.LLM_MODEL,
                    temperature=0.2,
                    google_api_key=config.GOOGLE_API_KEY,
                )
                logger.info(f"AI models initialized successfully. LLM: {config.LLM_MODEL}")
            except Exception as e:
                logger.error(f"Failed to initialize AI models: {e}")

    def ingest_documents(self) -> None:
        if not self.embeddings:
            logger.error("Cannot ingest: embeddings model is not initialised.")
            return
        
        if not os.path.exists(config.DATA_DIR):
            os.makedirs(config.DATA_DIR)
            logger.info(f"Created data directory. Place your PDFs there.")
            return

        logger.info(f"[1/4] Loading PDFs...")
        loader = DirectoryLoader(config.DATA_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
        documents = loader.load()
        
        if not documents:
            logger.warning("No PDFs found.")
            return

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(documents)
        
        logger.info(f"[3/4] Building FAISS Index...")
        vector_store = FAISS.from_documents(chunks, self.embeddings)
        
        if os.path.exists(config.INDEX_DIR):
            import shutil
            shutil.rmtree(config.INDEX_DIR)
            
        vector_store.save_local(config.INDEX_DIR)
        logger.info("✅ FAISS Index Saved Successfully.")

    def load_retrieval_chain(self):
        if not self.embeddings or not self.llm:
            return None

        if not os.path.exists(config.INDEX_DIR):
            logger.error("FAISS index not found.")
            return False

        try:
            vector_store = FAISS.load_local(
                config.INDEX_DIR,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            retriever = vector_store.as_retriever(search_kwargs={"k": 3}) # k=3 to save tokens

            prompt = PromptTemplate.from_template(SYSTEM_PROMPT)

            chain = (
                {"context": retriever | _format_docs, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )
            return chain
        except Exception as e:
            logger.error(f"Chain load error: {e}")
            return None

    def stream_query(self, chain, user_input: str) -> Iterator[str]:
        try:
            for chunk in chain.stream(user_input):
                yield chunk
        except Exception as e:
            logger.exception(f"Unhandled error in stream_query: {e}")
            if "429" in str(e):
                yield "⚠️ API Rate limit reached. Please wait 60 seconds or use a new API key."
            else:
                yield f"⚠️ An error occurred: {str(e)}"

rag_pipeline = RAGPipeline()