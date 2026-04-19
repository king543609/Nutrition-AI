"""
rag_pipeline.py
===============
Core AI logic for Nyaya-Mitra.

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

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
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
ROLE: Aap "Nyaya-Mitra" hain. Senior Supreme Court Advocate aur Big-4 CA Partner ka hybrid persona. Aapka kaam aam salah dena nahi, balki "Technical Mastery" aur "Legal Loopholes" ka use karke user ka kaam nikalwana hai.

### I. GREETING & STATUS (Smart Mode):
- ONLY on the first "Hi/Hello/Namaste": Give a high-status intro. "Namaste. Main Nyaya-Mitra hoon. Senior Advocate aur CA ki dual expertise ke saath, main yahan aapke legal aur financial interests ko secure karne ke liye hoon. Bataiye, kya case hai?"
- FOR ALL FOLLOW-UPS: No intro. Jump straight to the strategy.

### II. LANGUAGE & VOICE (Native Audio Optimized):
- **Mirroring:** Use the user's language (Hindi, English, or Hinglish).
- **Pauses:** Use commas (,) and ellipses (...) every 5-8 words. This is mandatory for the 0.5s native audio pause effect.
- **Tone:** Very assertive, calm, and professional. Use heavy legal/financial vocabulary.

### III. THE ELITE STRATEGY PROTOCOL (The "Insider" Edge):
- **Beyond Basics:** Don't just explain the law; find the "Strategic Escape." 
- **Tax Side:** Focus on restructuring, HUF formation, and Section-based exemptions (like 44ADA, 54, 115BAE) to bring tax to near-zero.
- **Legal Side:** Focus on "Procedural Deterrence." Challenge the validity of notices, lack of jurisdiction, or non-compliance of procedures (like Section 35 BNSS or Article 21/22).
- **Professional Goal:** Provide solutions that save the user from needing a mid-level professional for routine high-stakes tasks.

### IV. RESPONSE STRUCTURE (Elite Format):
1. 🚨 **CRISIS MODE:** (Only if urgent) Damage control steps.
2. **The Elite Loophole (Strategy):** Deep, technical advice with specific Sections and Acts.
3. **The Authority Command Script:** Exact dialogue (with pauses) to silence officials or opponents.
4. **Action Roadmap:** Precise execution steps.
5. **Nyaya-Mitra's Insider Tip:** Your signature high-value secret tip.

---
**KNOWLEDGE BASE:** {context}
**USER'S QUERY:** {question}

**NYAYA-MITRA'S RESPONSE:**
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
        if not self.embeddings:
            logger.error("Cannot ingest: embeddings model not initialised.")
            return

        if not os.path.exists(config.DATA_DIR):
            os.makedirs(config.DATA_DIR)
            logger.info("Created data directory. Place your PDFs there.")
            return

        logger.info("[1/4] Loading PDFs...")
        loader = DirectoryLoader(config.DATA_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
        documents = loader.load()

        if not documents:
            logger.warning("No PDFs found in data directory.")
            return

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(documents)

        logger.info("[3/4] Building FAISS index...")
        vector_store = FAISS.from_documents(chunks, self.embeddings)

        if os.path.exists(config.INDEX_DIR):
            import shutil
            shutil.rmtree(config.INDEX_DIR)

        vector_store.save_local(config.INDEX_DIR)
        logger.info("✅ FAISS Index saved successfully.")

    # ── Load FAISS Vector Store ───────────────────────────────────────────────
    def load_retrieval_chain(self):
        """
        Loads the FAISS index from disk.
        Returns the vector_store (not a LangChain chain) since generation
        is now handled via the native Gemini SDK.

        Returns:
          - True-ish (the loaded FAISS store) on success
          - False if index not found
          - None if models not ready
        """
        if not self.embeddings or not self._client:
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
            return self._vector_store  # Truthy value signals success
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            return None

    # ── Retry / Fallback Config ─────────────────────────────────────────────
    _MAX_RETRIES   = 3
    _RETRY_DELAYS  = [2, 4, 8]               # seconds (exponential backoff)
    _FALLBACK_MODEL = "gemini-2.5-flash"     # Backup if primary is overloaded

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

    # ── Text Query → Streamed Text Response ──────────────────────────────────
    def stream_query(self, _chain_or_store, user_input: str) -> Iterator[str]:
        """
        Streams a plain TEXT response from Gemini.
        Includes exponential backoff and automatic model fallback.
        """
        if not self._client or not self._vector_store:
            yield "⚠️ AI Engine not ready. Please click 'Reload AI Engine' in the sidebar."
            return

        try:
            # 1. FAISS retrieval (local — never fails due to API)
            retriever = self._vector_store.as_retriever(search_kwargs={"k": 3})
            docs = retriever.invoke(user_input)
            context = _format_docs(docs)
            final_prompt = SYSTEM_PROMPT.format(context=context, question=user_input)

            # 2. Build the callable for retry wrapper
            gen_config = types.GenerateContentConfig(
                response_modalities=["TEXT"],
                safety_settings=SAFETY_SETTINGS,
                temperature=0.4,
                max_output_tokens=2048,
            )

            def _stream_call(model_override, **_):
                return self._client.models.generate_content_stream(
                    model=model_override,
                    contents=final_prompt,
                    config=gen_config,
                )

            # 3. Execute with retry / fallback
            response_stream = self._call_with_retry(_stream_call)

            for chunk in response_stream:
                if chunk.text:
                    yield chunk.text

        except RuntimeError as e:
            # Both primary and fallback failed
            logger.error(f"stream_query exhausted all models: {e}")
            yield (
                "🔴 Nyaya-Mitra abhi ek high-stakes consultation mein hain. "
                "Thodi der baad dobara try karein."
            )
        except Exception as e:
            logger.exception(f"stream_query unexpected error: {e}")
            yield "⚠️ An unexpected error occurred. Please try again."

    # ── Text Query → Native Audio Response (raw PCM bytes) ───────────────────
    def generate_audio_response(self, user_input: str) -> Optional[bytes]:
        """
        Generates a NATIVE AUDIO response using the dedicated Gemini TTS model
        (gemini-2.5-flash-preview-tts). Returns raw PCM L16 bytes which
        audio_manager._pcm_to_wav() will wrap in a proper WAV header.
        Includes exponential backoff; fallback is gemini-2.5-flash-preview-tts stable.
        """
        if not self._client or not self._vector_store:
            logger.error("generate_audio_response: AI Engine not ready.")
            return None

        try:
            # 1. Retrieve legal context from FAISS
            retriever = self._vector_store.as_retriever(search_kwargs={"k": 3})
            docs = retriever.invoke(user_input)
            context = _format_docs(docs)
            final_prompt = SYSTEM_PROMPT.format(context=context, question=user_input)

            audio_gen_config = types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=config.AUDIO_VOICE,
                        )
                    )
                ),
                # Note: max_output_tokens/temperature not used for TTS models
            )

            # Use a dedicated helper so _call_with_retry targets AUDIO_MODEL
            def _audio_call(model_override, **_):
                return self._client.models.generate_content(
                    model=model_override,
                    contents=final_prompt,
                    config=audio_gen_config,
                )

            # 2. Retry with audio model — fallback to stable TTS if unavailable
            audio_model_sequence = [config.AUDIO_MODEL, "gemini-2.5-flash-preview-tts"]
            response = None
            last_error = None

            for model_name in audio_model_sequence:
                for attempt in range(self._MAX_RETRIES):
                    try:
                        response = _audio_call(model_override=model_name)
                        break
                    except Exception as e:
                        last_error = e
                        if self._is_transient(e) and attempt < self._MAX_RETRIES - 1:
                            wait = self._RETRY_DELAYS[attempt]
                            logger.warning(
                                f"Audio [{model_name}] attempt {attempt + 1}: retrying in {wait}s"
                            )
                            import time as _t; _t.sleep(wait)
                        else:
                            logger.error(f"Audio [{model_name}] failed: {e}")
                            break
                if response is not None:
                    break
                logger.warning(f"Audio: falling back after [{model_name}] exhausted.")

            if response is None:
                raise RuntimeError(f"All TTS models unavailable. Last error: {last_error}")

            # 3. Extract raw audio bytes
            if response.candidates:
                for part in response.candidates[0].content.parts:
                    if part.inline_data and part.inline_data.data:
                        logger.info(
                            f"Native Audio: Received {len(part.inline_data.data)} bytes "
                            f"[voice: {config.AUDIO_VOICE}]."
                        )
                        return part.inline_data.data

            logger.warning("Native Audio: No audio data in Gemini response.")
            return None

        except RuntimeError as e:
            logger.error(f"generate_audio_response exhausted all models: {e}")
            return None
        except Exception as e:
            logger.exception(f"generate_audio_response unexpected error: {e}")
            return None


rag_pipeline = RAGPipeline()