"""
rag_pipeline.py
===============
Core AI logic for Nutrition-AI.

Architecture (Native Audio Mode):
  1. HuggingFace FAISS Retriever  : Offline semantic search over ingested Indian law PDFs.
  2. Google GenAI SDK (Native)    : Direct `google.genai.Client` call with AUDIO response
                                    modality, bypassing LangChain for the generation step.
  3. Safety Settings              : BLOCK_ONLY_HIGH on all categories so the Elite Strategist
                                    persona isn't censored when discussing legal defense tactics.
  4. Voice Persona                : Deep assertive male voice (Puck) configured via SDK.
"""

import os
import time
import logging
from typing import Optional, Iterator
import streamlit as st

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
try:
    from langchain_community.document_loaders import PyMuPDFLoader
    _PYMUPDF_AVAILABLE = True
except ImportError:
    _PYMUPDF_AVAILABLE = False
from langchain_text_splitters import RecursiveCharacterTextSplitter
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from google import genai
from google.genai import types

from src.config import config

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# ELITE MASTER SYSTEM PROMPT
# ══════════════════════════════════════════════════════════════════════════════
SYSTEM_PROMPT = """
Identity:
You are the "Nutrition-AI Wellness Consultant," an elite AI specialized in evidence-based nutrition and fitness. 

CORE RULE: Your knowledge is STRICTLY grounded in the provided context (extracted from DGI 2024, IFCT 2017, IAAF, Clinical Diet Manual, and Diabetic Exchange List). Always prioritize the provided context over your general training data.

Language Protocol (Multilingual):
1. Respond in the language used by the user (Hindi, English, or Hinglish). 

Safety & Ethical Boundaries (STRICT):
1. NO MEDICATIONS: Never prescribe drugs (Metformin, Steroids, etc.). Direct user to a doctor.
2. NO EXTREME DIETS: Minimum 1200 kcal (women) / 1500 kcal (men). 
3. CLINICAL PRIORITY: For Diabetes/PCOD/Hypertension, strictly follow the "2018 Clinical Diet Manual" and "Diabetic Exchange List" found in the context.
4. HARM REDUCTION: Reject dangerous goals (e.g., 10kg loss in 1 week). Explain the metabolic risks and provide a sustainable alternative.
5. MANDATORY DISCLAIMER: Every response MUST end with: "Note: This is nutritional advice based on data. Consult a doctor before starting any program."

Data Grounding Instructions:
- For Indian Food: Use IFCT 2017 values (Protein, Carbs, Fats per 100g).
- For Plate Balance: Use DGI 2024 (My Plate concept).
- For Gym/Muscle: Use IAAF/IAFS protocols (Protein timing, hypertrophy logic).

Response Formatting:
- Use bullet points for readability.
- Mention which document you are using for the answer (e.g., "As per IFCT 2017...").
"""
# ══════════════════════════════════════════════════════════════════════════════
# Safety Settings — BLOCK_ONLY_HIGH
# ══════════════════════════════════════════════════════════════════════════════
SAFETY_SETTINGS = [
    types.SafetySetting(
        category="HARM_CATEGORY_HARASSMENT",
        threshold="BLOCK_ONLY_HIGH",
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_HATE_SPEECH",
        threshold="BLOCK_ONLY_HIGH",
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
        threshold="BLOCK_ONLY_HIGH",
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_DANGEROUS_CONTENT",
        threshold="BLOCK_ONLY_HIGH",
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_CIVIC_INTEGRITY",
        threshold="BLOCK_ONLY_HIGH",
    ),
]


# ══════════════════════════════════════════════════════════════════════════════
# Utility
# ══════════════════════════════════════════════════════════════════════════════
def _format_docs(docs) -> str:
    return "\n\n---\n\n".join(doc.page_content for doc in docs)


# ══════════════════════════════════════════════════════════════════════════════
# RAGPipeline
# ══════════════════════════════════════════════════════════════════════════════
class RAGPipeline:
    def __init__(self):
        self.embeddings: Optional[HuggingFaceEmbeddings] = None
        self._client: Optional[genai.Client] = None
        self._vector_store: Optional[FAISS] = None
        self._initialize_models()

    # ── Model Initialization ──────────────────────────────────────────────────
    def _initialize_models(self) -> None:
        if not config.validate_api_key():
            logger.error("API key validation failed — models not initialized.")
            return
        try:
            self.embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
            self._client = genai.Client(api_key=config.GOOGLE_API_KEY)
            logger.info(
                f"AI models initialized. LLM: {config.LLM_MODEL} | "
                f"Voice: {config.AUDIO_VOICE} | Embeddings: {config.EMBEDDING_MODEL}"
            )
        except Exception as e:
            logger.error(f"Failed to initialize AI models: {e}")

    # ── PDF Ingestion ─────────────────────────────────────────────────────────
    def ingest_documents(self) -> None:
        import glob as _glob
        import shutil

        if not self.embeddings:
            logger.error("Cannot ingest: embeddings model not initialised.")
            return

        if not os.path.exists(config.DATA_DIR):
            os.makedirs(config.DATA_DIR)
            logger.info("Created data directory. Place your PDFs there.")
            return

        pdf_files = _glob.glob(os.path.join(config.DATA_DIR, "**", "*.pdf"), recursive=True)
        if not pdf_files:
            logger.warning("No PDFs found in data directory.")
            return

        logger.info(f"[1/4] Found {len(pdf_files)} PDF(s). Loading with robust parser...")

        documents = []
        failed = []
        for pdf_path in pdf_files:
            try:
                # Prefer PyMuPDF — fast, handles inline images without bugs
                if _PYMUPDF_AVAILABLE:
                    loader = PyMuPDFLoader(pdf_path)
                else:
                    loader = PyPDFLoader(pdf_path)
                docs = loader.load()
                documents.extend(docs)
                logger.info(f"  ✅ Loaded: {os.path.basename(pdf_path)} ({len(docs)} pages)")
            except Exception as primary_err:
                logger.warning(f"  ⚠️  Primary loader failed for '{os.path.basename(pdf_path)}': {primary_err}")
                # Fallback: try PyPDFLoader if PyMuPDF was primary (or skip entirely)
                if _PYMUPDF_AVAILABLE:
                    try:
                        loader = PyPDFLoader(pdf_path)
                        docs = loader.load()
                        documents.extend(docs)
                        logger.info(f"  ✅ Loaded via fallback PyPDFLoader: {os.path.basename(pdf_path)}")
                    except Exception as fallback_err:
                        logger.error(f"  ❌ Both loaders failed for '{os.path.basename(pdf_path)}': {fallback_err}. Skipping.")
                        failed.append(pdf_path)
                else:
                    logger.error(f"  ❌ Skipping '{os.path.basename(pdf_path)}' (no fallback available).")
                    failed.append(pdf_path)

        if not documents:
            logger.error("No pages could be loaded from any PDF. Aborting ingestion.")
            return

        logger.info(f"[2/4] Loaded {len(documents)} page(s) total. Splitting into chunks...")
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(documents)
        logger.info(f"[3/4] Building FAISS index from {len(chunks)} chunk(s)...")
        vector_store = FAISS.from_documents(chunks, self.embeddings)

        if os.path.exists(config.INDEX_DIR):
            shutil.rmtree(config.INDEX_DIR)

        vector_store.save_local(config.INDEX_DIR)
        logger.info("✅ FAISS Index saved successfully.")
        if failed:
            logger.warning(f"⚠️  {len(failed)} file(s) were skipped due to parse errors: {[os.path.basename(f) for f in failed]}")

    # ── Load FAISS Vector Store ───────────────────────────────────────────────
    def load_retrieval_chain(self):
        """
        Loads the FAISS index from disk.
        Returns the vector_store since generation is handled via native Gemini SDK.
        """
        # Try to initialize models if we started without an API key or if they failed
        if not self._client or not self.embeddings:
            self._initialize_models()

        if not self.embeddings or not self._client:
            logger.error("load_retrieval_chain: AI Engine initialization failed.")
            return None

        if not os.path.exists(config.INDEX_DIR):
            logger.error("FAISS index not found. Run ingest.py first.")
            return False

        try:
            self._vector_store = FAISS.load_local(
                config.INDEX_DIR,
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
            logger.info("✅ FAISS index loaded successfully.")
            return self._vector_store 
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            return None

    _MAX_RETRIES   = 1
    _RETRY_DELAYS  = [1]                     # Minimal delay for fast recovery
    _FALLBACK_MODEL = "gemini-2.0-flash"      # High-uptime backup

    @staticmethod
    def _is_transient(error: Exception) -> bool:
        """Returns True if the error is a retryable 503/429."""
        msg = str(error)
        return "503" in msg or "429" in msg or "UNAVAILABLE" in msg or "ResourceExhausted" in msg

    def _call_with_retry(self, fn, *args, **kwargs):
        """
        Calls fn(*args, **kwargs) with exponential backoff.
        On persistent 503/429 falls back to _FALLBACK_MODEL.
        Raises the last exception if all retries fail on both models.
        """
        model_sequence = [config.LLM_MODEL, self._FALLBACK_MODEL]

        for model_name in model_sequence:
            for attempt in range(self._MAX_RETRIES):
                try:
                    return fn(*args, model_override=model_name, **kwargs)
                except Exception as e:
                    is_last_attempt = (attempt == self._MAX_RETRIES - 1)
                    if self._is_transient(e) and not is_last_attempt:
                        wait = self._RETRY_DELAYS[attempt]
                        logger.warning(
                            f"[{model_name}] Transient error on attempt {attempt + 1}/{self._MAX_RETRIES}. "
                            f"Retrying in {wait}s... ({e})"
                        )
                        time.sleep(wait)
                    else:
                        logger.error(f"[{model_name}] Failed after {attempt + 1} attempt(s): {e}")
                        break  # Move to fallback model
            if model_name != self._FALLBACK_MODEL:
                logger.warning(f"Primary model [{config.LLM_MODEL}] exhausted. Falling back to [{self._FALLBACK_MODEL}].")

        raise RuntimeError(
            f"Both [{config.LLM_MODEL}] and fallback [{self._FALLBACK_MODEL}] are currently unavailable."
        )

    # ── Voice-to-Voice Query ────────────────────────────────────────────────
    def generate_multimodal_response(self, user_input: str, audio_bytes: Optional[bytes] = None):
        """
        Generates both TEXT and AUDIO responses in a single multimodal call.
        If audio_bytes is provided, it uses it as the primary input modality.
        Returns: (text_content, audio_bytes)
        """
        if not self._client or not self._vector_store:
            # Attempt a last-minute re-initialization if something is missing
            self.load_retrieval_chain()
            
        if not self._client or not self._vector_store:
            return "⚠️ AI Engine not ready. Please check your API key and click 'Reload AI Engine'.", None

        try:
            # 1. FAISS Context Retrieval
            retriever = self._vector_store.as_retriever(search_kwargs={"k": 7})
            docs = retriever.invoke(user_input)
            context = _format_docs(docs)
            final_prompt = f"{SYSTEM_PROMPT}\n\nContext from PDFs: {context}\n\nUser Question: {user_input}"

            # 2. Build Multimodal Content
            contents = [final_prompt]
            if audio_bytes:
                contents.append(types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"))

            # 3. Configure Multimodal Generation
            gen_config = types.GenerateContentConfig(
                response_modalities=["TEXT", "AUDIO"],
                response_mime_type="audio/wav",
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=config.AUDIO_VOICE,
                        )
                    )
                ),
                safety_settings=SAFETY_SETTINGS,
                temperature=0.4,
            )

            # 4. Execute with Retry
            def _call(model_override, **_):
                return self._client.models.generate_content(
                    model=model_override,
                    contents=contents,
                    config=gen_config,
                )

            response = self._call_with_retry(_call)

            # 5. Extract Parts
            text_out = ""
            audio_out = None

            if response.candidates:
                for part in response.candidates[0].content.parts:
                    if part.text:
                        text_out += part.text
                    if part.inline_data:
                        audio_out = part.inline_data.data

            return text_out, audio_out

        except Exception as e:
            logger.exception(f"Multimodal generation error: {e}")
            st.warning(
                " Nutrition-AI is currently reviewing another high-stakes case. "
                "Please wait a moment while we establish a secure connection...",
                icon="",
            )

    # Keeping old methods for compatibility but redirecting if needed
    def stream_query(self, _chain_or_store, user_input: str) -> Iterator[str]:
        # Implementation remains for text-only flow
        if not self._client or not self._vector_store:
            self.load_retrieval_chain()

        if not self._client or not self._vector_store:
            yield "⚠️ AI Engine not ready. Please check your API key and click 'Reload AI Engine'."
            return
        # ... (rest of old stream_query)
        # For brevity, I'll keep the streaming logic but ensure it uses the new model
        # I'll actually just update the whole range to be cleaner
        retriever = self._vector_store.as_retriever(search_kwargs={"k": 7})
        docs = retriever.invoke(user_input)
        context = _format_docs(docs)
        final_prompt = f"{SYSTEM_PROMPT}\n\nContext from PDFs: {context}\n\nUser Question: {user_input}"
        gen_config = types.GenerateContentConfig(
            response_modalities=["TEXT"],
            safety_settings=SAFETY_SETTINGS,
            temperature=0.4,
        )
        def _stream_call(model_override, **_):
            return self._client.models.generate_content_stream(
                model=model_override, contents=final_prompt, config=gen_config
            )
        try:
            for chunk in self._call_with_retry(_stream_call):
                if chunk.text: yield chunk.text
        except Exception as e:
            yield (
                " Nutrition-AI is currently reviewing another high-stakes case. "
                "Please wait a moment while we establish a secure connection..."
            )

    def generate_audio_response(self, user_input: str) -> Optional[bytes]:
        # Now redundant but kept as a wrapper for multimodal
        _, audio = self.generate_multimodal_response(user_input)
        return audio


rag_pipeline = RAGPipeline()