"""
Configuration file for AI Research Crawler
Modify these settings according to your needs
"""

# Output directories
OUTPUT_DIR = "ai_papers"
LOGS_DIR = "logs"
CACHE_DIR = "cache"

# API Keys - Set these as environment variables
import os
SEMANTIC_SCHOLAR_API_KEY = os.getenv('SEMANTIC_SCHOLAR_API_KEY', None)
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', None)
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', None)

# Rate limiting (requests per second)
RATE_LIMIT_RPS = 0.5  # Conservative default

# Search settings
DEFAULT_MAX_RESULTS = 50
DEFAULT_SOURCES = ['arxiv', 'semantic_scholar']

# ArXiv settings
ARXIV_DELAY_SECONDS = 3.0  # Required by arXiv
ARXIV_DEFAULT_CATEGORY = 'cs.AI'  # AI/ML category

# Download settings
DOWNLOAD_TIMEOUT = 30  # seconds
MAX_RETRIES = 5
BACKOFF_FACTOR = 1

# User Agent (identify your crawler)
USER_AGENT = (
    "AcademicPaperBot/1.0 (Educational research crawler; "
    "+https://github.com/yourrepo; contact@youremail.com)"
)

# Logging level
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR

# OpenAI settings for summarization
OPENAI_MODEL = "gpt-4o-mini"  # Cost-effective model for summarization
OPENAI_MAX_TOKENS = 12000  # Maximum tokens for summary (3-4x daha uzun özetler)
OPENAI_TEMPERATURE = 0.3  # Lower temperature for more focused summaries
SUMMARIZE_PDFS = True  # Enable automatic PDF summarization

# Search topics (for batch processing)
SEARCH_TOPICS = {
    "Deep Learning": [
        "deep learning computer vision",
        "neural architecture search",
        "transformer models"
    ],
    "Reinforcement Learning": [
        "reinforcement learning",
        "policy gradient methods",
        "multi-agent reinforcement learning"
    ],
    "Natural Language Processing": [
        "natural language processing",
        "large language models",
        "text generation"
    ]
}
