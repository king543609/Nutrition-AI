import os
import tempfile
import base64
import logging
from io import BytesIO

import speech_recognition as sr
from gtts import gTTS

logger = logging.getLogger(__name__)

def audio_to_text(audio_bytes: bytes) -> str:
    """Converts audio bytes from Streamlit mic to text via Google Speech Recognition."""
    recognizer = sr.Recognizer()
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as fp:
            fp.write(audio_bytes)
            tmp_path = fp.name
        
        with sr.AudioFile(tmp_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            
        os.remove(tmp_path)
        logger.info("Successfully converted audio to text.")
        return text
    except sr.UnknownValueError:
        logger.warning("Speech Recognition could not understand audio.")
        return "[Audio Error: Could not understand audio]"
    except sr.RequestError as e:
        logger.error(f"Speech Recognition service error: {e}")
        return "[Audio Error: Service unavailable]"
    except Exception as e:
        logger.error(f"Unexpected error in audio_to_text: {e}")
        return f"[Audio Error: {str(e)}]"

def generate_autoplay_audio_html(text: str) -> str:
    """Converts text to an HTML audio tag with base64 encoded audio for autoplay."""
    try:
        tts = gTTS(text=text, lang="en", tld="co.in")
        fp = BytesIO()
        tts.write_to_fp(fp)
        b64 = base64.b64encode(fp.getvalue()).decode()
        
        md = f"""
            <audio autoplay="true">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """
        return md
    except Exception as e:
        logger.error(f"Error generating TTS audio: {e}")
        return ""
