"""
Configuration Module
Centralized configuration for the RAG system
"""

class Config:
    """Configuration settings for the RAG system"""
    
    # Chunking settings
    CHUNK_SIZE_STANDARD = 1000
    CHUNK_SIZE_FINANCIAL = 2000  # Larger chunks for financial docs
    CHUNK_SIZE_SHORT = 500  # Smaller chunks for lists/short docs
    CHUNK_OVERLAP = 200
    
    # Retrieval settings
    TOP_K_RETRIEVAL = 5
    TOP_K_MULTI_STEP = 3  # For multi-step retrieval
    SEMANTIC_WEIGHT = 0.7
    KEYWORD_WEIGHT = 0.3
    
    # LLM settings
    MAX_TOKENS = 2000
    MODEL = "claude-3-haiku-20240307"
    
    # Source type priorities (higher = more important)
    SOURCE_PRIORITIES = {
        'financial': 3,  # Financial docs for financial questions
        'corporate': 2,  # Corporate docs for company info
        'technical': 2,  # Technical docs for technical questions
        'research': 2,   # Research docs for research questions
        'news-media': 1,
        'web-docs': 1,
        'wikipedia-reference': 0.5,
        'academic-papers': 1.5  # Academic papers for research questions
    }

