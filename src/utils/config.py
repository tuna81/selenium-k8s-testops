from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


def _as_bool(value: Optional[str], default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _as_int(value: Optional[str], default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


@dataclass
class Config:
    base_url: str = os.getenv("BASE_URL", "https://useinsider.com")
    headless: bool = _as_bool(os.getenv("HEADLESS"), default=True)
    wait_timeout: int = _as_int(os.getenv("WAIT_TIMEOUT"), default=20)


config = Config()
