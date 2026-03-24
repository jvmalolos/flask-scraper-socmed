from __future__ import annotations

from typing import Iterable

import requests

from app.config import settings
from app.scrapers.base import BaseScraper, ScrapeRequest, ScraperError
from app.scrapers.utils import infer_ph_location


class YouTubeScraper(BaseScraper):
    platform = 'youtube'
    search_endpoint = 'https://www.googleapis.com/youtube/v3/search'
    videos_endpoint = 'https://www.googleapis.com/youtube/v3/videos'

    def scrape(self, request: ScrapeRequest) -> Iterable[dict]:
        if not settings.youtube_api_key:
            raise ScraperError('Missing YOUTUBE_API_KEY in .env')

        rows: list[dict] = []

        for keyword in request.keywords:
            params = {
                'key': settings.youtube_api_key,
                'part': 'snippet',
                'q': keyword,
                'type': 'video',
                'maxResults': min(max(request.limit_per_keyword, 1), 50),
                'regionCode': 'PH',
                'relevanceLanguage': 'en',
                'order': 'date',
            }

            resp = requests.get(self.search_endpoint, params=params, timeout=30)
            if resp.status_code != 200:
                raise ScraperError(f'YouTube search error {resp.status_code}: {resp.text[:300]}')

            data = resp.json()
            items = data.get('items', []) or []
            ids = [it.get('id', {}).get('videoId') for it in items if it.get('id', {}).get('videoId')]

            video_locations = {}
            if ids:
                meta_params = {
                    'key': settings.youtube_api_key,
                    'part': 'recordingDetails',
                    'id': ','.join(ids),
                }
                meta_resp = requests.get(self.videos_endpoint, params=meta_params, timeout=30)
                if meta_resp.status_code == 200:
                    for vid in meta_resp.json().get('items', []):
                        rec = vid.get('recordingDetails', {})
                        video_locations[vid['id']] = rec.get('locationDescription')

            for item in items:
                video_id = item.get('id', {}).get('videoId')
                if not video_id:
                    continue

                snippet = item.get('snippet', {})
                title = snippet.get('title', '')
                description = snippet.get('description', '')
                text = f'{title}\n{description}'.strip()
                explicit_loc = video_locations.get(video_id)
                location = explicit_loc or infer_ph_location(title, description, snippet.get('channelTitle'))

                rows.append(
                    {
                        'platform': self.platform,
                        'external_id': video_id,
                        'keyword': keyword,
                        'post_text': text,
                        'location': location,
                        'post_url': f'https://www.youtube.com/watch?v={video_id}',
                        'post_date': snippet.get('publishedAt'),
                    }
                )

        return rows
