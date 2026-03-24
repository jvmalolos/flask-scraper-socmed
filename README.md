# Social Media Scraper Web App

This app lets you click a button to scrape a specific platform and save results in one SQLite database.

Fields stored:
- `post_text`
- `location`
- `post_url`
- `platform`
- `post_date`
- `keyword`

## Duplicate protection
Duplicates are blocked at the database level with:
- `UNIQUE(platform, external_id)`
- `UNIQUE(platform, post_url)`

Insert logic uses `ON CONFLICT DO NOTHING`, so duplicate posts are skipped automatically.

## Supported platforms
- X (Twitter API v2)
- YouTube Data API v3
- Facebook (Graph API Page posts)
- Threads (Threads API account posts)

## Setup
1. Create and activate your venv.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Add API keys to `.env` (copy from `.env.example`):
   - `X_BEARER_TOKEN=...`
   - `YOUTUBE_API_KEY=...`
   - `FACEBOOK_ACCESS_TOKEN=...`
   - `FACEBOOK_PAGE_IDS=123456789,987654321`
   - `THREADS_ACCESS_TOKEN=...`
   - `THREADS_USER_ID=...`
4. Run:
   ```bash
   python main.py
   ```
5. Open `http://127.0.0.1:5000`.

## API endpoint
- `GET /api/posts` returns the latest stored rows in JSON.

## Notes on Facebook/Threads
- Facebook connector pulls recent posts from the Page IDs you configure, then filters by your keywords.
- Threads connector pulls recent posts from the configured Threads user, then filters by your keywords.
