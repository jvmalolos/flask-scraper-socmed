from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from app.config import settings


def get_connection() -> sqlite3.Connection:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            '''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                external_id TEXT NOT NULL,
                keyword TEXT NOT NULL,
                post_text TEXT,
                location TEXT,
                post_url TEXT NOT NULL,
                post_date TEXT,
                scraped_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(platform, external_id),
                UNIQUE(platform, post_url)
            )
            '''
        )
        conn.execute(
            'CREATE INDEX IF NOT EXISTS idx_posts_platform_date ON posts(platform, post_date DESC)'
        )


def insert_posts(rows: Iterable[dict]) -> tuple[int, int]:
    inserted = 0
    duplicates = 0

    with get_connection() as conn:
        for row in rows:
            cur = conn.execute(
                '''
                INSERT INTO posts (
                    platform,
                    external_id,
                    keyword,
                    post_text,
                    location,
                    post_url,
                    post_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(platform, external_id) DO NOTHING
                ''',
                (
                    row['platform'],
                    row['external_id'],
                    row['keyword'],
                    row.get('post_text'),
                    row.get('location'),
                    row['post_url'],
                    row.get('post_date'),
                ),
            )

            if cur.rowcount == 1:
                inserted += 1
            else:
                duplicates += 1

    return inserted, duplicates


def fetch_recent(limit: int = 100) -> list[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(
            '''
            SELECT platform, keyword, post_text, location, post_url, post_date, scraped_at
            FROM posts
            ORDER BY scraped_at DESC
            LIMIT ?
            ''',
            (limit,),
        )
        return cur.fetchall()
