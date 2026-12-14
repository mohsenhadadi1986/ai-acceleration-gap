"""Central logging configuration."""

from __future__ import annotations

import logging
import sys

from .config import get_settings


def setup_logging() -> None:
    """Configure root logging once for the API process."""
    settings = get_settings()
    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        stream=sys.stdout,
        force=True,
    )
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
