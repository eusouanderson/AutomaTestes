from __future__ import annotations

import logging
import sys


def configure_logging(level: str) -> None:
    """Configure consistent structured logging output."""

    logging.basicConfig(
        level=level.upper(),
        stream=sys.stdout,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
