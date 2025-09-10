import os
from typing import Dict, Any

class Settings:
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Data Storage
    DATA_DIR: str = os.getenv("DATA_DIR", "data/companies")
    
    # Crawler Configuration
    CRAWLER_MAX_DEPTH: int = int(os.getenv("CRAWLER_MAX_DEPTH", "5"))
    CRAWLER_TIMEOUT: int = int(os.getenv("CRAWLER_TIMEOUT", "30000"))
    CRAWLER_HEADLESS: bool = os.getenv("CRAWLER_HEADLESS", "true").lower() == "true"
    
    # Representative Values Configuration
    NUMERIC_BOUNDARY_VALUES = [0, 1, -1, 100, 1000, 999999, -999999]
    NUMERIC_TYPICAL_VALUES = [2, 3, 5, 10, 25, 50, 100]
    NUMERIC_EDGE_CASES = [0.5, 1.5, 2.5, 99.9, 100.1]
    
    # Self-Healing Configuration
    SIMILARITY_THRESHOLD: float = 0.5
    MAX_FALLBACK_ATTEMPTS: int = 5
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/ui_mapper.log")

settings = Settings()