"""
Nutrition-AI — Main Application Entry Point
==========================================
A sophisticated AI Health & Vitality Advisor combining:
  • RAG over Nutritional & Clinical PDFs (IFCT, DGI, Clinical Diet Manuals)
  • Streaming Gemini 1.5 Pro responses
  • Adaptive Lottie Owl animations
  • Voice input (STT) and native voice output (Gemini Audio)
"""

import time
import uuid
import logging
import streamlit as st
from streamlit_mic_recorder import mic_recorder
from src.utils.pdf_generator import create_consultation_report

# ── Page config must be the VERY first Streamlit call ──────────────────────────
st.set_page_config(
    page_title="Nutrition-AI | Health & Vitality",
    page_icon="🧬",
    layout="wide",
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
@st.cache_resource(show_spinner="Loading Nutrition-AI knowledge base…")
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
        st.markdown('<span class="sidebar-label">Health & Vitality</span>', unsafe_allow_html=True)
        st.markdown("""
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Dietary Guidelines</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Workout Strategies</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Supplement Index</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Recovery Optimization</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Hydration Logs</span></div>
            <div class="library-item"><span class="library-dot"></span><span class="library-text">Longevity Protocols</span></div>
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
        st.caption(f"Nutrition-AI v{APP_VERSION}")

        st.divider()
        if st.button("Reload AI Engine", use_container_width=True,
                     help="Clear cache and reload the model", icon="🔄"):
            st.cache_resource.clear()
            st.rerun()

        st.divider()
        st.markdown('<span class="sidebar-label">Strategy Export</span>', unsafe_allow_html=True)
        if st.session_state.chat_history:
            pdf_bytes = create_consultation_report(st.session_state.chat_history, st.session_state.session_id)
            st.download_button(
                label="Download Health Protocol",
                data=pdf_bytes,
                file_name=f"Nutrition_Protocol_{st.session_state.session_id[:8]}.pdf",
                mime="application/pdf",
                use_container_width=True,
                icon="📊"
            )
        else:
            st.info("Start a session your health protocol export.", icon="🌱")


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
        "idle":     ("Ready to Optimize", "dot-ready"),
        "thinking": ("Analyzing Biometrics...", "dot-thinking"),
        "speaking": ("Delivering Health Insights", "dot-speaking")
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

            # ── Multimodal Generation: Text + Audio in one go ──
            if st.session_state.is_audio_query:
                with st.spinner("🎙️ Nutrition-AI is formulating your health protocol…"):
                    raw_audio = st.session_state.get("raw_audio_bytes")
                    full_answer, audio_bytes_response = rag_pipeline.generate_multimodal_response(user_q, raw_audio)
                st.session_state.play_audio = audio_bytes_response
            else:
                with st.chat_message("assistant"):
                    # Seamless streaming: spinner clears once tokens arrive
                    full_answer = st.write_stream(rag_pipeline.stream_query(None, user_q))

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            # Persist text to history and MongoDB
            st.session_state.chat_history.append({"role": "assistant", "content": full_answer})
            mongo.save_message(st.session_state.session_id, "assistant", full_answer)
            st.session_state.ui_state = "speaking" if st.session_state.is_audio_query else "idle"

        except Exception as e:
            logger.error(f"Generation error: {e}")
            st.toast("Sync required...", icon="🧬")
            st.error(" Session interrupted. Re-establishing link... Please try again.")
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
        query_text = st.chat_input("State your goal or track your latest meal…")
    with mic_col:
        st.markdown('<div class="audio-recorder-wrapper">', unsafe_allow_html=True)
        audio_data = mic_recorder(
            start_prompt="🎙️",
            stop_prompt="⏹️",
            key='recorder',
            use_container_width=True
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if audio_data:
        audio_bytes = audio_data['bytes']
    else:
        audio_bytes = None

    # ── Resolve query source ───────────────────────────────────────────────
    user_query: str | None = None
    is_audio = False

    if query_text:
        user_query = query_text.strip()
    elif audio_bytes:
        with st.spinner("🎙️ Transcribing for health context lookup…"):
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
