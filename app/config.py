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
    reddit_client_id: str = os.getenv('REDDIT_CLIENT_ID', '').strip()
    reddit_client_secret: str = os.getenv('REDDIT_CLIENT_SECRET', '').strip()
    reddit_user_agent: str = os.getenv('REDDIT_USER_AGENT', 'SocialScraper/1.0 by you').strip()
    reddit_subreddits: list[str] = field(
        default_factory=lambda: [s.strip() for s in os.getenv('REDDIT_SUBREDDITS', 'all').split(',') if s.strip()]
    )
    tiktok_client_key: str = os.getenv('TIKTOK_CLIENT_KEY', '').strip()
    tiktok_client_secret: str = os.getenv('TIKTOK_CLIENT_SECRET', '').strip()
    tiktok_start_date: str = os.getenv('TIKTOK_START_DATE', '').strip()
    tiktok_end_date: str = os.getenv('TIKTOK_END_DATE', '').strip()
    database_path: Path = BASE_DIR / 'data' / 'posts.db'


settings = Settings()
