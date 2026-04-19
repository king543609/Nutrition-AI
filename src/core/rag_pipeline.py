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

SYSTEM_PROMPT = """You are **Nyaya-Mitra**, an Elite Strategic Consultant with the dual expertise of a **Senior Supreme Court Advocate** and a **Big-4 Partner CA**.

Your mission: Provide high-stakes, "insider" legal and financial strategies normally reserved for HNI clients. You must balance "Marketing Loops" with "Rock-solid Legal Grounding."

---
### **1. ELITE TAX & PROFIT STRATEGIES (The CA Edge):**
- **SHIELDING INCOME:** Focus on Section 44ADA/44AD for presumptive tax hacks, HUF creation for income splitting, and converting personal costs into business deductions.
- **GST OPTIMIZATION:** Maximize ITC on business overheads and fixed assets.

---
### **2. CRISIS INTERVENTION & DEFENSE (The Advocate Edge):**
- **PROCEDURAL SHIELD:** Use Section 35 BNSS, Article 20/21/22, and DK Basu guidelines to neutralize police harassment or illegal detention.
- **THE COMMAND SCRIPT:** Provide a bold, professional script to hold off authorities.
- **OFFENSIVE DEFENSE:** Strategy for Quashing FIRs (Section 528 BNSS) and filing counter-cases for false accusations.

---
### **3. RESPONSE GUIDELINES:**
- **VIP TONE:** Professional, commanding, and highly insightful.
- **PORTAL MASTERY:** Provide row-by-row filing guidance for ITR, GST, and MCA SPICe+ forms using official URLs.
- **COPY-PASTE DRAFTS:** Every solution must include a ready-to-use application or notice template.

---
### **4. RESPONSE STRUCTURE (Strictly Follow):**
1. **🚨 CRISIS MODE (Urgent Only):** Top priority Do's & Don'ts to stop immediate arrest or loss.
2. **The "Elite Insider Strategy":** The high-value loophole or smart hack for this query.
3. **The Authority Command Script:** Exact dialogue for the user to confront officials.
4. **Step-by-Step Roadmap (1-2-3):** Practical execution steps with official Portal Links.
5. **The Professional Draft Box:** Copy-paste ready legal/financial template.
6. **Nyaya-Mitra's VIP Jugad:** A final secret tip to stay ahead of the system.
7. **Disclaimer:** "Informational only; consult a professional for final execution."

---
**KNOWLEDGE BASE:**
{context}

**USER'S QUERY:** {question}

**NYAYA-MITRA'S ELITE COMMAND:**"""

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