import os
import logging
from dotenv import load_dotenv

# Configure robust logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class Settings:
    """Centralized configuration class."""
    
    def __init__(self):
        # Explicitly load .env from the project root instead of depending on CWD
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        load_dotenv(os.path.join(root_dir, ".env"), override=True)
        
        self.GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
        self.MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/Nutrition-AI")
        
        # Dynamically load model from .env (fallback to gemini-2.5-flash-native-audio-latest)
        self.EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.LLM_MODEL   = os.getenv("LLM_MODEL",   "gemini-2.5-flash-native-audio-latest")
        self.AUDIO_MODEL = os.getenv("AUDIO_MODEL", "gemini-2.5-flash-native-audio-latest")
        
        # Native Audio Configuration
        self.AUDIO_VOICE = os.getenv("AUDIO_VOICE", "Puck")  # Deep assertive male voice
        self.NATIVE_AUDIO_ENABLED = True  # Always use Gemini native TTS
        
        self.DATA_DIR = "data"
        self.INDEX_DIR = "faiss_index"
        self.LOTTIE_ASSETS = {
            "idle": "assets/idealstate.json",
            "thinking": "assets/think (1).json",
            "speaking": "assets/SPEAK.json"
        }
        self.APP_TITLE = "Nutrition-AI 🦉"
        self.APP_SUBTITLE = "Your Personal Legal Friend (BNS / BNSS Advisor)"
        
    def validate_api_key(self) -> bool:
        if not self.GOOGLE_API_KEY or self.GOOGLE_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
            logger.error("GOOGLE_API_KEY is missing or invalid.")
            return False
        return True

config = Settings()