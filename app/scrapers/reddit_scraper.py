from __future__ import annotations

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class RedditScraper(BaseScraper):
    platform = 'reddit'

    def _get_access_token(self) -> str:
        if not settings.reddit_client_id or not settings.reddit_client_secret:
            raise ScraperError('Missing REDDIT_CLIENT_ID or REDDIT_CLIENT_SECRET in .env')

        headers = {
            'User-Agent': settings.reddit_user_agent,
        }
        data = {
            'grant_type': 'client_credentials',
        }

        resp = requests.post(
            'https://www.reddit.com/api/v1/access_token',
            auth=(settings.reddit_client_id, settings.reddit_client_secret),
            headers=headers,
            data=data,
            timeout=30,
        )
        if resp.status_code != 200:
            raise ScraperError(f'Reddit token error {resp.status_code}: {resp.text[:300]}')

        token = resp.json().get('access_token')
        if not token:
            raise ScraperError('Reddit token response missing access_token')
        return token

    def scrape(self, request: ScrapeRequest):
        token = self._get_access_token()

        headers = {
            'Authorization': f'Bearer {token}',
            'User-Agent': settings.reddit_user_agent,
        }

        rows: list[dict] = []
        subreddits = settings.reddit_subreddits or ['all']

        for keyword in request.keywords:
            for subreddit in subreddits:
                endpoint = f'https://oauth.reddit.com/r/{subreddit}/search'
                params = {
                    'q': keyword,
                    'limit': min(max(request.limit_per_keyword, 1), 100),
                    'sort': 'new',
                    'restrict_sr': 'true' if subreddit != 'all' else 'false',
                    'raw_json': 1,
                }

                resp = requests.get(endpoint, headers=headers, params=params, timeout=30)
                if resp.status_code != 200:
                    raise ScraperError(f'Reddit search error {resp.status_code}: {resp.text[:300]}')

                children = ((resp.json().get('data') or {}).get('children') or [])
                for child in children:
                    data = child.get('data') or {}
                    post_id = data.get('id')
                    if not post_id:
                        continue

                    title = (data.get('title') or '').strip()
                    selftext = (data.get('selftext') or '').strip()
                    text = f'{title}\n{selftext}'.strip()
                    location = infer_ph_location(text, data.get('subreddit'))

                    permalink = data.get('permalink') or ''
                    url = data.get('url') or ''
                    post_url = f'https://www.reddit.com{permalink}' if permalink else url

                    rows.append(
                        {
                            'platform': self.platform,
                            'external_id': post_id,
                            'keyword': keyword,
                            'post_text': text,
                            'location': location,
                            'post_url': post_url,
                            'post_date': data.get('created_utc'),
                        }
                    )

        return rows
