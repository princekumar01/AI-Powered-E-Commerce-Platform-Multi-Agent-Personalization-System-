"""Backend configuration module.

Exposes the configuration values referenced across the backend package:
- LLM_API_KEY
- LLM_MODEL
- DB_CONFIG

This module reads environment variables and will read `backend/.env` if present
(as a lightweight convenience in local development).
"""
from __future__ import annotations

import os
from typing import Dict

# Try to load backend/.env if it exists (best-effort, no external dependency)
_env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(_env_path):
    try:
        with open(_env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                # Do not overwrite already-set env vars
                os.environ.setdefault(k, v)
    except Exception:
        pass

# LLM config
LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
LLM_MODEL: str = os.getenv("LLM_MODEL", "")

# Database config
DB_CONFIG: Dict[str, str] = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", os.getenv("POSTGRES_DB", "")),
    "user": os.getenv("DB_USER", os.getenv("POSTGRES_USER", "")),
    "password": os.getenv("DB_PASSWORD", os.getenv("POSTGRES_PASSWORD", "")),
}

__all__ = ["LLM_API_KEY", "LLM_MODEL", "DB_CONFIG"]
