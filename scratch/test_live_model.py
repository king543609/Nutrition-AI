from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

model_name = "gemini-3.1-flash-live-preview"

try:
    print(f"Testing {model_name}...")
    response = client.models.generate_content(
        model=model_name,
        contents="Say 'Live connected'",
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "AUDIO"],
            response_mime_type="audio/wav"
        )
    )
    print("Success! Model supports native audio modality.")
except Exception as e:
    print(f"Error: {e}")
