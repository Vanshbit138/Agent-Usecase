"""
Logging configuration.
"""
import logging
import sys
import os
from pathlib import Path
from core.config import settings


def setup_logging():
    """Configure logging for the application."""
    # Create logs directory
    log_file = Path(settings.LOG_FILE)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Try to create log file, fallback to stdout only if permission denied
    handlers = [logging.StreamHandler(sys.stdout)]
    try:
        # Remove existing file if permission denied
        if log_file.exists() and not os.access(log_file.parent, os.W_OK):
            log_file.unlink()
        handlers.append(logging.FileHandler(log_file, mode='w'))
    except (PermissionError, OSError) as e:
        # If we can't write to file, just use stdout
        print(f"Warning: Could not write to log file: {e}")
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=handlers
    )
    
    # Set specific logger levels
    logging.getLogger("sqlalchemy.engine").setLevel(logging.ERROR)
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    
    logger = logging.getLogger(__name__)
    logger.info("Logging configured successfully")

