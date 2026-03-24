from __future__ import annotations

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class FacebookScraper(BaseScraper):
    platform = 'facebook'

    def scrape(self, request: ScrapeRequest):
        if not settings.facebook_access_token:
            raise ScraperError('Missing FACEBOOK_ACCESS_TOKEN in .env')
        if not settings.facebook_page_ids:
            raise ScraperError('Missing FACEBOOK_PAGE_IDS in .env (comma-separated page IDs)')

        rows: list[dict] = []
        keyword_lc = [k.lower() for k in request.keywords]

        for page_id in settings.facebook_page_ids:
            url = f'https://graph.facebook.com/v21.0/{page_id}/posts'
            params = {
                'access_token': settings.facebook_access_token,
                'fields': 'id,message,created_time,permalink_url,place',
                'limit': min(max(request.limit_per_keyword, 1), 100),
            }
            resp = requests.get(url, params=params, timeout=30)
            if resp.status_code != 200:
                raise ScraperError(f'Facebook API error {resp.status_code}: {resp.text[:300]}')

            for post in (resp.json().get('data') or []):
                text = (post.get('message') or '').strip()
                if not text:
                    continue

                text_lc = text.lower()
                matched_keywords = [k for k in keyword_lc if k in text_lc]
                if not matched_keywords:
                    continue

                place = post.get('place') or {}
                explicit_location = place.get('name')
                location = explicit_location or infer_ph_location(text)

                for matched in matched_keywords:
                    rows.append(
                        {
                            'platform': self.platform,
                            'external_id': post['id'],
                            'keyword': matched,
                            'post_text': text,
                            'location': location,
                            'post_url': post.get('permalink_url') or f'https://www.facebook.com/{post["id"]}',
                            'post_date': post.get('created_time'),
                        }
                    )

        return rows
