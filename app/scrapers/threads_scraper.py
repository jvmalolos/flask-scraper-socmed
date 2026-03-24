from __future__ import annotations

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class ThreadsScraper(BaseScraper):
    platform = 'threads'

    def scrape(self, request: ScrapeRequest):
        if not settings.threads_access_token:
            raise ScraperError('Missing THREADS_ACCESS_TOKEN in .env')
        if not settings.threads_user_id:
            raise ScraperError('Missing THREADS_USER_ID in .env')

        # Threads API currently returns posts from the configured account.
        # We apply keyword filtering locally before inserting.
        url = f'https://graph.threads.net/v1.0/{settings.threads_user_id}/threads'
        params = {
            'access_token': settings.threads_access_token,
            'fields': 'id,text,timestamp,permalink',
            'limit': min(max(request.limit_per_keyword, 1), 100),
        }

        resp = requests.get(url, params=params, timeout=30)
        if resp.status_code != 200:
            raise ScraperError(f'Threads API error {resp.status_code}: {resp.text[:300]}')

        rows: list[dict] = []
        keyword_lc = [k.lower() for k in request.keywords]

        for thread in (resp.json().get('data') or []):
            text = (thread.get('text') or '').strip()
            if not text:
                continue

            text_lc = text.lower()
            matched_keywords = [k for k in keyword_lc if k in text_lc]
            if not matched_keywords:
                continue

            location = infer_ph_location(text)
            for matched in matched_keywords:
                rows.append(
                    {
                        'platform': self.platform,
                        'external_id': thread['id'],
                        'keyword': matched,
                        'post_text': text,
                        'location': location,
                        'post_url': thread.get('permalink') or f'https://www.threads.net/t/{thread["id"]}',
                        'post_date': thread.get('timestamp'),
                    }
                )

        return rows
