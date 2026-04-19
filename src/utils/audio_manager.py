"""
audio_manager.py
================
Handles all audio I/O for Nyaya-Mitra.

- STT  : Local `speech_recognition` transcribes mic audio to text,
         which is used only for FAISS semantic retrieval.
- TTS  : gTTS REMOVED. Audio is generated natively by Gemini TTS model
         (gemini-2.5-flash-preview-tts) and returned as raw PCM L16 bytes.
         This module wraps those bytes in a proper WAV file header so
         any browser <audio> tag can play them directly.
"""

import io
import os
import wave
import base64
import tempfile
import logging

import speech_recognition as sr

logger = logging.getLogger(__name__)

# Gemini TTS output spec (confirmed from API response)
_PCM_SAMPLE_RATE  = 24000   # Hz
_PCM_NUM_CHANNELS = 1       # Mono
_PCM_SAMPLE_WIDTH = 2       # 16-bit = 2 bytes per sample


# ── Speech-to-Text (for FAISS query resolution only) ─────────────────────────
def audio_to_text(audio_bytes: bytes) -> str:
    """
    Converts raw audio bytes (Streamlit mic recorder output, WAV) to text
    via Google Web Speech API.  The resulting text is used ONLY to retrieve
    relevant legal context from the FAISS vector store — NOT for generation.
    """
    recognizer = sr.Recognizer()
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as fp:
            fp.write(audio_bytes)
            tmp_path = fp.name

        with sr.AudioFile(tmp_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language="hi-IN")

        os.remove(tmp_path)
        logger.info("STT: Transcribed mic audio for FAISS retrieval.")
        return text

    except sr.UnknownValueError:
        logger.warning("STT: Could not understand audio.")
        return "[Audio Error: Could not understand audio]"
    except sr.RequestError as e:
        logger.error(f"STT: Recognition service error: {e}")
        return "[Audio Error: STT service unavailable]"
    except Exception as e:
        logger.error(f"STT: Unexpected error: {e}")
        return f"[Audio Error: {str(e)}]"


# ── PCM → WAV wrapper ─────────────────────────────────────────────────────────
def _pcm_to_wav(pcm_bytes: bytes) -> bytes:
    """
    Wraps raw PCM L16 bytes from Gemini into a proper WAV file in memory.
    Without this header, browsers reject the audio silently.
    """
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(_PCM_NUM_CHANNELS)
        wf.setsampwidth(_PCM_SAMPLE_WIDTH)
        wf.setframerate(_PCM_SAMPLE_RATE)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


# ── Native Audio Playback (Gemini PCM → WAV → Autoplay HTML) ─────────────────
def generate_autoplay_audio_html(audio_bytes: bytes) -> str:
    """
    Accepts raw PCM audio bytes from the Gemini TTS API, wraps them in a
    WAV header, then encodes as base64 for inline browser autoplay.

    Input : raw PCM L16 bytes  (from Gemini's inline_data.data)
    Output: HTML <audio autoplay> string, or "" on failure.
    """
    if not audio_bytes:
        logger.warning("Native Audio: Received empty audio bytes — skipping playback.")
        return ""

    try:
        wav_bytes = _pcm_to_wav(audio_bytes)
        b64 = base64.b64encode(wav_bytes).decode("utf-8")
        html = f"""
        <audio autoplay="true" controls
               style="width:100%; margin-top:8px; border-radius:8px; outline:none;">
            <source src="data:audio/wav;base64,{b64}" type="audio/wav">
            Your browser does not support audio playback.
        </audio>
        """
        logger.info(
            f"Native Audio: WAV ready — {len(wav_bytes):,} bytes "
            f"({_PCM_SAMPLE_RATE}Hz mono 16-bit)."
        )
        return html
    except Exception as e:
        logger.error(f"Native Audio: Failed to encode audio for playback: {e}")
        return ""
