import logging
from src.config import config
from src.core.rag_pipeline import rag_pipeline

logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Nutrition-AI Data Ingestion Service...")
    
    if not config.validate_api_key():
        logger.error("Ingestion aborted: Invalid or missing GOOGLE_API_KEY in .env")
        return
        
    rag_pipeline.ingest_documents()
    logger.info("Ingestion process finished.")

if __name__ == "__main__":
    main()
