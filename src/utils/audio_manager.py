"""
audio_manager.py
================
Handles all audio I/O for Nutrition-AI.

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
def generate_autoplay_audio_html(audio_bytes: bytes, is_wav: bool = True) -> str:
    """
    Accepts audio bytes, encodes as base64 for inline browser autoplay.
    
    Args:
        audio_bytes: raw bytes (PCM or WAV)
        is_wav: If True, assumes bytes already have WAV header. 
                If False, wraps PCM bytes in a WAV header.
    """
    if not audio_bytes:
        return ""

    try:
        final_bytes = audio_bytes if is_wav else _pcm_to_wav(audio_bytes)
        b64 = base64.b64encode(final_bytes).decode("utf-8")
        html = f"""
        <div id="audio-chip" style="
            display: flex; align-items: center; gap: 8px; 
            padding: 8px 16px; background: rgba(3, 31, 65, 0.08); 
            border: 1px solid rgba(203, 167, 47, 0.2); 
            border-radius: 12px; margin-top: 10px;
            animation: fadeIn 0.4s ease;
        ">
            <span style="font-size: 16px;">🔊</span>
            <span style="font-size: 0.8rem; font-weight: 500; color: #1D3557;">Nutrition-AI is speaking...</span>
        </div>
        <audio id="autoplay-audio" autoplay style="display:none;">
            <source src="data:audio/wav;base64,{b64}" type="audio/wav">
        </audio>
        <script>
            var aud = document.getElementById('autoplay-audio');
            var chip = document.getElementById('audio-chip');
            if(aud) {{
                aud.onended = function() {{ 
                    chip.style.opacity = '0';
                    setTimeout(() => chip.remove(), 500);
                }};
            }}
        </script>
        <style>
            @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: translateY(0); }} }}
        </style>
        """
        return html
    except Exception as e:
        logger.error(f"Native Audio: Failed to encode audio for playback: {e}")
        return ""
