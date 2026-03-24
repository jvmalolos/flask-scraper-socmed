from __future__ import annotations

from typing import Iterable

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class XScraper(BaseScraper):
    platform = 'x'
    endpoint = 'https://api.twitter.com/2/tweets/search/recent'

    def scrape(self, request: ScrapeRequest) -> Iterable[dict]:
        if not settings.x_bearer_token:
            raise ScraperError('Missing X_BEARER_TOKEN in .env')

        headers = {'Authorization': f'Bearer {settings.x_bearer_token}'}
        rows: list[dict] = []

        for keyword in request.keywords:
            query = f'({keyword}) -is:retweet'
            params = {
                'query': query,
                'max_results': min(max(request.limit_per_keyword, 10), 100),
                'tweet.fields': 'created_at,author_id,geo,text',
                'expansions': 'author_id,geo.place_id',
                'user.fields': 'location',
                'place.fields': 'full_name,country,country_code',
            }

            resp = requests.get(self.endpoint, headers=headers, params=params, timeout=30)
            if resp.status_code != 200:
                raise ScraperError(f'X API error {resp.status_code}: {resp.text[:300]}')

            payload = resp.json()
            users = {
                u['id']: u
                for u in payload.get('includes', {}).get('users', [])
                if isinstance(u, dict)
            }
            places = {
                p['id']: p
                for p in payload.get('includes', {}).get('places', [])
                if isinstance(p, dict)
            }

            for item in payload.get('data', []) or []:
                tweet_id = item['id']
                text = item.get('text', '')
                author = users.get(item.get('author_id', ''), {})
                author_location = author.get('location')

                place_name = None
                geo = item.get('geo') or {}
                place_id = geo.get('place_id')
                if place_id and place_id in places:
                    place = places[place_id]
                    place_name = place.get('full_name') or place.get('country')

                location = place_name or author_location or infer_ph_location(text)

                rows.append(
                    {
                        'platform': self.platform,
                        'external_id': tweet_id,
                        'keyword': keyword,
                        'post_text': text,
                        'location': location,
                        'post_url': f'https://x.com/i/web/status/{tweet_id}',
                        'post_date': item.get('created_at'),
                    }
                )

        return rows
