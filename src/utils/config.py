"""
Configuration settings for FinSight AI
Centralized configuration for AI models, database, and application settings
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# ============================================================================
# AI MODEL SETTINGS
# ============================================================================

# Sentence-BERT Model Configuration
MODEL_NAME = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
MAX_SEQUENCE_LENGTH = 512
BATCH_SIZE = 32

# Model device (CPU or CUDA)
DEVICE = "cpu"  # Change to "cuda" if GPU available

# ============================================================================
# DATABASE SETTINGS
# ============================================================================

# ChromaDB Configuration
CHROMA_DB_DIR = PROJECT_ROOT / "data" / "chroma_db"
COLLECTION_NAME = "financial_articles"
DISTANCE_METRIC = "cosine"  # cosine, l2, or ip

# Vector Database Settings
VECTOR_DB_SETTINGS = {
    "anonymized_telemetry": False,
    "allow_reset": True,
}

# ============================================================================
# DATA COLLECTION SETTINGS
# ============================================================================

# Web Scraping Configuration
SCRAPE_RATE_LIMIT = 2.0  # Seconds between requests
MAX_ARTICLES_PER_CATEGORY = 20
SCRAPE_TIMEOUT = 10  # Request timeout in seconds

# Data Directories
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
CATEGORIES_FILE = PROJECT_ROOT / "data" / "investopedia_categories.txt"

# ============================================================================
# RECOMMENDATION ENGINE SETTINGS
# ============================================================================

# Default Recommendation Parameters
DEFAULT_N_RECOMMENDATIONS = 5
DEFAULT_SIMILARITY_THRESHOLD = 0.3
MIN_SIMILARITY_THRESHOLD = 0.0
MAX_SIMILARITY_THRESHOLD = 1.0

# Algorithm Weights
CONTENT_BASED_WEIGHT = 0.7
TRENDING_WEIGHT = 0.2
DIVERSITY_WEIGHT = 0.1

# ============================================================================
# API SETTINGS
# ============================================================================

# FastAPI Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
API_RELOAD = True
API_DEBUG = True

# CORS Settings
CORS_ORIGINS = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:8501",
]

# ============================================================================
# STREAMLIT SETTINGS
# ============================================================================

# Streamlit UI Configuration
UI_PORT = 8501
UI_TITLE = "FinSight AI - Financial Content Recommendations"
UI_ICON = "🎯"
UI_LAYOUT = "wide"

# UI Theme
UI_THEME = {
    "primaryColor": "#1f77b4",
    "backgroundColor": "#ffffff",
    "secondaryBackgroundColor": "#f0f2f6",
    "textColor": "#262730",
}

# ============================================================================
# LOGGING SETTINGS
# ============================================================================

# Logging Configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ============================================================================
# PERFORMANCE SETTINGS
# ============================================================================

# Caching Configuration
ENABLE_CACHING = True
CACHE_TTL = 3600  # Cache time-to-live in seconds (1 hour)

# Performance Optimization
ENABLE_GPU = False  # Set True if CUDA available
NUM_WORKERS = 4  # Number of parallel workers
MAX_MEMORY_GB = 4  # Maximum memory usage

# ============================================================================
# FEATURE FLAGS
# ============================================================================

# Enable/Disable Features
ENABLE_TRENDING_NEWS = True
ENABLE_REAL_TIME_SCRAPING = False
ENABLE_ANALYTICS = True
ENABLE_USER_FEEDBACK = False

# ============================================================================
# VALIDATION SETTINGS
# ============================================================================

# Input Validation
MIN_QUERY_LENGTH = 3
MAX_QUERY_LENGTH = 1000
MIN_ARTICLE_LENGTH = 100
MAX_ARTICLE_LENGTH = 50000

# ============================================================================
# CATEGORY CONFIGURATION
# ============================================================================

# Financial Article Categories
CATEGORIES = [
    "Investing",
    "Markets",
    "Personal Finance",
    "Cryptocurrency",
    "Economics",
    "Trading",
    "Stocks",
    "Bonds",
    "ETFs",
    "Mutual Funds",
]

# Category Colors (for UI)
CATEGORY_COLORS = {
    "Investing": "#1f77b4",
    "Markets": "#ff7f0e",
    "Personal Finance": "#2ca02c",
    "Cryptocurrency": "#d62728",
    "Economics": "#9467bd",
    "Trading": "#8c564b",
}

# ============================================================================
# ERROR MESSAGES
# ============================================================================

ERROR_MESSAGES = {
    "model_load_failed": "Failed to load AI model. Please check your internet connection.",
    "db_connection_failed": "Failed to connect to vector database.",
    "no_results_found": "No relevant articles found. Try a different query.",
    "invalid_input": "Invalid input. Please provide a valid financial query.",
    "scraping_failed": "Failed to scrape articles. Please check the URL.",
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_data_dir(subdir: str = None) -> Path:
    """Get data directory path"""
    base_dir = PROJECT_ROOT / "data"
    if subdir:
        return base_dir / subdir
    return base_dir


def get_model_config() -> dict:
    """Get model configuration dictionary"""
    return {
        "model_name": MODEL_NAME,
        "embedding_dim": EMBEDDING_DIMENSION,
        "max_length": MAX_SEQUENCE_LENGTH,
        "batch_size": BATCH_SIZE,
        "device": DEVICE,
    }


def get_db_config() -> dict:
    """Get database configuration dictionary"""
    return {
        "persist_directory": str(CHROMA_DB_DIR),
        "collection_name": COLLECTION_NAME,
        "distance_metric": DISTANCE_METRIC,
        "settings": VECTOR_DB_SETTINGS,
    }


def get_recommendation_config() -> dict:
    """Get recommendation engine configuration"""
    return {
        "n_recommendations": DEFAULT_N_RECOMMENDATIONS,
        "similarity_threshold": DEFAULT_SIMILARITY_THRESHOLD,
        "content_weight": CONTENT_BASED_WEIGHT,
        "trending_weight": TRENDING_WEIGHT,
        "diversity_weight": DIVERSITY_WEIGHT,
    }


# ============================================================================
# ENVIRONMENT VARIABLE OVERRIDES
# ============================================================================

# Override with environment variables if present
MODEL_NAME = os.getenv("MODEL_NAME", MODEL_NAME)
API_PORT = int(os.getenv("API_PORT", API_PORT))
LOG_LEVEL = os.getenv("LOG_LEVEL", LOG_LEVEL)
ENABLE_GPU = os.getenv("ENABLE_GPU", "false").lower() == "true"

# Create necessary directories
os.makedirs(CHROMA_DB_DIR, exist_ok=True)
os.makedirs(RAW_DATA_DIR, exist_ok=True)
os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# ============================================================================
# CONFIGURATION VALIDATION
# ============================================================================

def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check critical paths
    if not PROJECT_ROOT.exists():
        errors.append(f"Project root does not exist: {PROJECT_ROOT}")
    
    # Check model settings
    if EMBEDDING_DIMENSION not in [384, 768, 1024]:
        errors.append(f"Invalid embedding dimension: {EMBEDDING_DIMENSION}")
    
    # Check thresholds
    if not (0 <= DEFAULT_SIMILARITY_THRESHOLD <= 1):
        errors.append(f"Invalid similarity threshold: {DEFAULT_SIMILARITY_THRESHOLD}")
    
    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")
    
    return True


# Validate on import
try:
    validate_config()
except ValueError as e:
    print(f"⚠️ Configuration warning: {e}")
