"""
Module for configuring logging across the application.

Ensures unified logging formatting for local console output and
cloud logs (e.g., AWS CloudWatch).
"""

import logging
import sys
from app.config import settings


def setup_logger(name: str = "ai_scriber") -> logging.Logger:
    """
    Sets up a logger with standard formatting.

    Args:
        name: The name of the logger.

    Returns:
        A configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handler additions if already initialized
    if logger.hasHandlers():
        return logger

    # Resolve log level from settings
    log_level_name = settings.LOG_LEVEL
    log_level = getattr(logging, log_level_name, logging.INFO)
    
    # Ensure it maps to a valid level integer
    if not isinstance(log_level, int):
        log_level = logging.INFO

    logger.setLevel(log_level)

    # Configure stdout stream handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    # Structured format helpful for tracking and debugging in production
    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] [%(name)s] [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


# Instantiate default logger
logger = setup_logger()
