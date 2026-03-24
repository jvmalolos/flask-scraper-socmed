from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


@dataclass(frozen=True)
class Settings:
    x_bearer_token: str = os.getenv('X_BEARER_TOKEN', '').strip()
    youtube_api_key: str = os.getenv('YOUTUBE_API_KEY', '').strip()
    facebook_access_token: str = os.getenv('FACEBOOK_ACCESS_TOKEN', '').strip()
    facebook_page_ids: list[str] = field(
        default_factory=lambda: [p.strip() for p in os.getenv('FACEBOOK_PAGE_IDS', '').split(',') if p.strip()]
    )
    threads_access_token: str = os.getenv('THREADS_ACCESS_TOKEN', '').strip()
    threads_user_id: str = os.getenv('THREADS_USER_ID', '').strip()
    database_path: Path = BASE_DIR / 'data' / 'posts.db'


settings = Settings()
