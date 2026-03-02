from __future__ import annotations

from functools import lru_cache

from app.core.settings import Settings


@lru_cache
def get_settings() -> Settings:
    """Returns cached settings instance."""

    return Settings()
