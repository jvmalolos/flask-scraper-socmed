from __future__ import annotations

from datetime import date, timedelta, timezone

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class TikTokScraper(BaseScraper):
    platform = 'tiktok'

    def _get_client_access_token(self) -> str:
        if not settings.tiktok_client_key or not settings.tiktok_client_secret:
            raise ScraperError('Missing TIKTOK_CLIENT_KEY or TIKTOK_CLIENT_SECRET in .env')

        # TikTok client credentials token endpoint.
        resp = requests.post(
            'https://open.tiktokapis.com/v2/oauth/token/',
            data={
                'client_key': settings.tiktok_client_key,
                'client_secret': settings.tiktok_client_secret,
                'grant_type': 'client_credentials',
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=30,
        )
        if resp.status_code != 200:
            raise ScraperError(f'TikTok token error {resp.status_code}: {resp.text[:300]}')

        body = resp.json()
        token = body.get('access_token') or ((body.get('data') or {}).get('access_token'))
        if not token:
            raise ScraperError('TikTok token response missing access_token')
        return token

    def _date_range(self) -> tuple[str, str]:
        if settings.tiktok_start_date and settings.tiktok_end_date:
            return settings.tiktok_start_date, settings.tiktok_end_date

        end = date.today()
        start = end - timedelta(days=7)
        return start.isoformat(), end.isoformat()

    def scrape(self, request: ScrapeRequest):
        token = self._get_client_access_token()
        start_date, end_date = self._date_range()

        rows: list[dict] = []

        for keyword in request.keywords:
            query_body = {
                'and': [
                    {'operation': 'EQ', 'field_name': 'keyword', 'field_values': [keyword]},
                    {'operation': 'EQ', 'field_name': 'region_code', 'field_values': ['PH']},
                ]
            }

            resp = requests.post(
                'https://open.tiktokapis.com/v2/research/video/query/?fields=id,video_description,create_time,region_code,username',
                headers={
                    'Authorization': f'Bearer {token}',
                    'Content-Type': 'application/json',
                },
                json={
                    'query': query_body,
                    'start_date': start_date,
                    'end_date': end_date,
                    'max_count': min(max(request.limit_per_keyword, 1), 100),
                },
                timeout=45,
            )
            if resp.status_code != 200:
                raise ScraperError(f'TikTok query error {resp.status_code}: {resp.text[:300]}')

            videos = ((resp.json().get('data') or {}).get('videos') or [])
            for video in videos:
                vid = str(video.get('id') or '')
                if not vid:
                    continue

                desc = (video.get('video_description') or '').strip()
                username = (video.get('username') or '').strip()
                location = 'Philippines' if (video.get('region_code') == 'PH') else infer_ph_location(desc)

                if username:
                    post_url = f'https://www.tiktok.com/@{username}/video/{vid}'
                else:
                    post_url = f'https://www.tiktok.com/video/{vid}'

                rows.append(
                    {
                        'platform': self.platform,
                        'external_id': vid,
                        'keyword': keyword,
                        'post_text': desc,
                        'location': location,
                        'post_url': post_url,
                        'post_date': video.get('create_time'),
                    }
                )

        return rows
