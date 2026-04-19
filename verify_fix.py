import os
import sys
import logging
from dotenv import load_dotenv
from src.core.rag_pipeline import rag_pipeline

# Configure logging at a basic level
logging.basicConfig(level=logging.INFO)

def test_chain():
    print("Initializing chain...")
    chain = rag_pipeline.load_retrieval_chain()
    if not chain:
        print("Chain failed to load (index missing or models not initialized).")
        return
    
    print("Running query: 'What is Bharatiya Nyaya Sanhita?'")
    try:
        # We join the fragments for easy printing
        full_response = ""
        for chunk in rag_pipeline.stream_query(chain, "What is Bharatiya Nyaya Sanhita?"):
            full_response += chunk
        
        print("\n--- RESPONSE START ---")
        print(full_response)
        print("--- RESPONSE END ---\n")
        
        if "⚠️" in full_response:
             print("Error detected in response (the warning badge).")
        elif len(full_response.strip()) < 10:
             print("Response is suspiciously short.")
        else:
             print("Chain seems healthy.")
             
    except Exception as e:
        print(f"Exception during query: {e}")

if __name__ == "__main__":
    test_chain()
