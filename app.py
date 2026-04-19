"""
Nyaya-Mitra — Main Application Entry Point
==========================================
A sophisticated AI Legal Advisor combining:
  • RAG over Indian legal PDFs (BNS, BNSS, BSA, Consumer Protection, Motor Vehicles)
  • Streaming Gemini Pro responses
  • Adaptive Lottie Owl animations
  • Voice input (STT) and voice output (TTS)
"""

import time
import uuid
import logging
import streamlit as st
from audio_recorder_streamlit import audio_recorder

# ── Page config must be the VERY first Streamlit call ──────────────────────────
st.set_page_config(
    page_title="Nyaya-Mitra | AI Legal Advisor",
    page_icon="🦉",
    layout="centered",
    initial_sidebar_state="expanded",
)

from src.config import config
from src.ui.theme import (
    inject_css, render_sidebar_header, render_top_bar, 
    render_affidavit_hero, render_lottie_state, render_footer
)
from src.core.rag_pipeline import rag_pipeline
from src.utils.audio_manager import audio_to_text, generate_autoplay_audio_html
from src.db.mongo_manager import mongo

logger = logging.getLogger(__name__)

# ── Version ────────────────────────────────────────────────────────────────────
APP_VERSION = "1.0.0"


# ══════════════════════════════════════════════════════════════════════════════
# Session State Initialisation
# ══════════════════════════════════════════════════════════════════════════════
def init_session_state() -> None:
    defaults = {
        "ui_state":       "idle",   # idle | thinking | speaking
        "chat_history":   [],
        "is_audio_query": False,
        "play_audio":     None,
        "session_id":     None,     # MongoDB session identifier
        "db_history_loaded": False, # Flag to load history only once
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    # Generate or restore a session ID stored in browser session
    if st.session_state.session_id is None:
        st.session_state.session_id = str(uuid.uuid4())
        mongo.create_session(st.session_state.session_id)


# ══════════════════════════════════════════════════════════════════════════════
# Cached Resource — RAG Chain (loaded once per session)
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource(show_spinner="Loading Nyaya-Mitra knowledge base…")
def get_rag_chain():
    if not config.validate_api_key():
        return None
    return rag_pipeline.load_retrieval_chain()


# ══════════════════════════════════════════════════════════════════════════════
# Sidebar
# ══════════════════════════════════════════════════════════════════════════════
def render_sidebar() -> None:
    with st.sidebar:
        render_sidebar_header()

        # ── Consultation ─────────────────────────────────────────────────
        st.markdown('<span class="sidebar-label">Consultation</span>', unsafe_allow_html=True)
        if st.button("New Query", use_container_width=True, type="primary", icon="💬"):
            st.session_state.chat_history = []
            st.session_state.ui_state = "idle"
            st.session_state.play_audio = None
            st.rerun()

        # ── Library ──────────────────────────────────────────────────────
        st.markdown('<span class="sidebar-label">Legal Library</span>', unsafe_allow_html=True)
        st.markdown("""
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Bharatiya Nyaya Sanhita (BNS)</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Bharatiya Nagarik Suraksha Sanhita</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Bharatiya Sakshya Adhiniyam (BSA)</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Consumer Protection Act</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Motor Vehicles Act</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">D.K. Basu Guidelines</span></div>
        """, unsafe_allow_html=True)

        st.divider()

        # ── System Status ────────────────────────────────────────────────
        st.markdown('<span class="sidebar-label">System</span>', unsafe_allow_html=True)
        if mongo.is_connected:
            total_q = mongo.get_total_queries()
            st.markdown(
                f'<div class="status-badge"><div class="status-dot"></div>'
                f'<span class="status-text">Connected &nbsp;·&nbsp; {total_q} queries</span></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-badge"><div class="status-dot offline"></div>'
                '<span class="status-text">Database Offline</span></div>',
                unsafe_allow_html=True,
            )
        st.caption(f"Nyaya-Mitra v{APP_VERSION}")

        st.divider()
        if st.button("Reload AI Engine", use_container_width=True,
                     help="Clear cache and reload the model", icon="🔄"):
            st.cache_resource.clear()
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# Chat Transcript Renderer
# ══════════════════════════════════════════════════════════════════════════════
def render_chat_history() -> None:
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


# ══════════════════════════════════════════════════════════════════════════════
# Main Application
# ══════════════════════════════════════════════════════════════════════════════
def main() -> None:
    # Inject styles & initialise
    inject_css()
    init_session_state()

    # Sidebar
    render_sidebar()

    # Dynamic Top Bar & Hero
    status_map = {
        "idle":     ("Ready for Counsel", "dot-ready"),
        "thinking": ("Researching Archive...", "dot-thinking"),
        "speaking": ("Delivering Answer", "dot-speaking")
    }
    label, dot = status_map.get(st.session_state.ui_state, status_map["idle"])
    render_top_bar(label, dot)

    # Affidavit Hero
    if not st.session_state.chat_history:
        render_affidavit_hero()

    # ── Validate the pipeline ──────────────────────────────────────────────
    rag_chain = get_rag_chain()
    if rag_chain is None:
        st.warning(
            "🔑 **API Key Missing** — Please add your `GOOGLE_API_KEY` to the `.env` file and restart the app.",
            icon="⚠️",
        )
        render_footer()
        return
    if rag_chain is False:
        st.warning(
            f"📂 **Knowledge Base Not Found** — Run `python ingest.py` to build the vector database from your PDFs in `{config.DATA_DIR}/`.",
            icon="⚠️",
        )
        render_footer()
        return

    # ── Load persisted chat history from MongoDB (once per session) ─────
    if mongo.is_connected and not st.session_state.db_history_loaded:
        persisted = mongo.load_chat_history(st.session_state.session_id)
        if persisted:
            st.session_state.chat_history = persisted
            logger.info(f"Loaded {len(persisted)} messages from MongoDB for session {st.session_state.session_id}")
        st.session_state.db_history_loaded = True
        mongo.update_session_activity(st.session_state.session_id)

    # ── Lottie Owl — stable empty container ────────────────────────────────
    lottie_container = st.empty()
    render_lottie_state(lottie_container, st.session_state.ui_state, config.LOTTIE_ASSETS)

    # ── Chat History ───────────────────────────────────────────────────────
    render_chat_history()

    # ── Core AI Generation Block ───────────────────────────────────────────
    if (
        st.session_state.ui_state == "thinking"
        and st.session_state.chat_history
        and st.session_state.chat_history[-1]["role"] == "user"
    ):
        user_q = st.session_state.chat_history[-1]["content"]

        try:
            start_time = time.perf_counter()

            # User-facing status — shown during retries & backoff waits
            with st.status(
                "⚖️ Nyaya-Mitra is currently in a high-stakes consultation. Please hold for a moment...",
                expanded=False,
            ):
                time.sleep(1.2)  # Let the Thinking animation show
                with st.chat_message("assistant"):
                    full_answer = st.write_stream(
                        rag_pipeline.stream_query(rag_chain, user_q)
                    )

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            # Persist text to history and MongoDB — only after confirmed success
            st.session_state.chat_history.append({"role": "assistant", "content": full_answer})
            mongo.save_message(st.session_state.session_id, "assistant", full_answer)
            mongo.log_query_stat(
                session_id=st.session_state.session_id,
                question=user_q,
                answer_length=len(full_answer),
                duration_ms=elapsed_ms,
                is_audio=st.session_state.is_audio_query,
            )

            st.session_state.ui_state = "speaking"

            # ── Native Audio: Generate Gemini voice response for mic queries ──
            if st.session_state.is_audio_query:
                with st.spinner("🎙️ Generating native voice response…"):
                    audio_bytes_response = rag_pipeline.generate_audio_response(user_q)
                # Store raw bytes (not text) for the audio player
                st.session_state.play_audio = audio_bytes_response

        except Exception as e:
            logger.error(f"Generation error: {e}")
            st.warning(
                "⚖️ Nyaya-Mitra is momentarily in a high-stakes consultation. "
                "Your query has been preserved — please try again in a moment.",
                icon="⚖️",
            )
            # Chat history is NOT appended on failure so client doesn't repeat themselves
            st.session_state.ui_state = "idle"

        st.rerun()

    # ── Autoplay Native Audio (raw bytes from Gemini) ──────────────────────
    if st.session_state.play_audio:
        # play_audio now holds raw WAV bytes from Gemini's native audio output
        html = generate_autoplay_audio_html(st.session_state.play_audio)
        if html:
            st.markdown(html, unsafe_allow_html=True)
        st.session_state.play_audio = None

    # ── Auto-revert from speaking → idle ───────────────────────────────────
    if st.session_state.ui_state == "speaking":
        time.sleep(2)
        st.session_state.ui_state = "idle"
        st.rerun()

    # ── Input Row  ─────────────────────────────────────────────────────────
    input_col, mic_col = st.columns([0.90, 0.10])
    with input_col:
        query_text = st.chat_input("State your query or cite a specific section…")
    with mic_col:
        st.markdown('<div class="audio-recorder-wrapper">', unsafe_allow_html=True)
        audio_bytes = audio_recorder(
            text="",
            recording_color="#CBA72F",
            neutral_color="#1D3557",
            icon_size="lg",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Resolve query source ───────────────────────────────────────────────
    user_query: str | None = None
    is_audio = False

    if query_text:
        user_query = query_text.strip()
    elif audio_bytes:
        with st.spinner("🎙️ Transcribing for legal context lookup…"):
            transcribed = audio_to_text(audio_bytes)
            # Also stash raw bytes for Gemini Native Audio generation later
            st.session_state["raw_audio_bytes"] = audio_bytes
        if transcribed and not transcribed.startswith("[Audio Error"):
            user_query = transcribed
            is_audio = True
        else:
            st.warning(f"Voice input issue: {transcribed}", icon="🎙️")

    # ── Handle new user query ──────────────────────────────────────────────
    if user_query:
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        mongo.save_message(st.session_state.session_id, "user", user_query)
        st.session_state.is_audio_query = is_audio
        st.session_state.ui_state = "thinking"
        st.rerun()

    # ── Footer ─────────────────────────────────────────────────────────────
    render_footer()


if __name__ == "__main__":
    main()
