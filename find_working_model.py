"""
Nutrition-AI — LLM Model Finder
Run: python find_working_model.py
It will test every available model and write which one works to 'working_model.txt'
"""
import os, sys
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY", "")
results = []

# Models confirmed to be in your API key's ListModels output
CANDIDATES = [
    "gemini-3.1-pro-preview",
    "gemini-3-flash-preview",
    "gemini-3-pro-preview",
    "gemini-2.5-flash-lite",
    "gemini-pro-latest",
    "gemini-flash-latest",
    "gemini-3-flash",
]

from langchain_google_genai import ChatGoogleGenerativeAI

print("Testing models... (results will be written to working_model.txt)")

for model_name in CANDIDATES:
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.2,
            google_api_key=api_key,
        )
        response = llm.invoke("Say the word OK and nothing else.")
        content = response.content
        results.append(f"[PASS] {model_name}: {repr(content[:60])}")
        print(f"  PASS: {model_name}")
    except Exception as e:
        err = str(e)[:120]
        results.append(f"[FAIL] {model_name}: {err}")
        print(f"  FAIL: {model_name} -> {err[:80]}")

# Write result file
with open("working_model.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(results))
    
print("\nDone! Check working_model.txt for results.")
