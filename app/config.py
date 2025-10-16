import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
LLM_MODEL = "llama-3.1-8b-instant"
LLM_TEMPERATURE = 0
LLM_MAX_TOKENS = 1000
LLM_TIMEOUT = 10
LLM_MAX_RETRIES = 1
GROQ_API_KEY = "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"

# Embeddings Configuration
EMBEDDINGS_MODEL = "sentence-transformers/all-mpnet-base-v2"

# Database Configuration
DATABASE_PATH = "documents.db"
RESUME_FOLDER = "Resume Database"

# Vector Store Configuration
VECTORSTORE_PATH = "vector_stores/resume_vectorstore"

# Search Configuration
DEFAULT_TOP_K = 10
MAX_SUMMARY_LENGTH = 2000