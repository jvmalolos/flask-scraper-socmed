from __future__ import annotations

from flask import Flask, jsonify, redirect, render_template, request, url_for

from app.database import fetch_recent, init_db, insert_posts
from app.scrapers import SCRAPERS, ScraperError
from app.scrapers.base import ScrapeRequest

app = Flask(__name__)
init_db()


def parse_keywords(raw: str) -> list[str]:
    tokens = [t.strip() for line in raw.splitlines() for t in line.split(',')]
    return [t for t in tokens if t]


@app.get('/')
def index():
    rows = fetch_recent(limit=50)
    return render_template('index.html', rows=rows, message=None, status='info')


@app.post('/scrape')
def scrape():
    platform = (request.form.get('platform') or '').strip().lower()
    keyword_input = request.form.get('keywords') or ''
    limit_raw = request.form.get('limit_per_keyword') or '10'

    keywords = parse_keywords(keyword_input)
    if not keywords:
        rows = fetch_recent(limit=50)
        return render_template(
            'index.html',
            rows=rows,
            message='Please provide at least one keyword.',
            status='error',
        )

    try:
        limit_per_keyword = max(1, min(int(limit_raw), 100))
    except ValueError:
        limit_per_keyword = 10

    scraper_cls = SCRAPERS.get(platform)
    if not scraper_cls:
        rows = fetch_recent(limit=50)
        return render_template(
            'index.html',
            rows=rows,
            message=f'Unsupported platform: {platform}',
            status='error',
        )

    scraper = scraper_cls()

    try:
        scraped_rows = list(scraper.scrape(ScrapeRequest(keywords=keywords, limit_per_keyword=limit_per_keyword)))
        inserted, duplicates = insert_posts(scraped_rows)
        msg = (
            f'Platform={platform} | scraped={len(scraped_rows)} | '
            f'inserted={inserted} | duplicates_skipped={duplicates}'
        )
        status = 'success'
    except ScraperError as exc:
        msg = str(exc)
        status = 'error'

    rows = fetch_recent(limit=50)
    return render_template('index.html', rows=rows, message=msg, status=status)


@app.get('/api/posts')
def api_posts():
    rows = [dict(r) for r in fetch_recent(limit=200)]
    return jsonify(rows)


@app.get('/health')
def health():
    return {'ok': True}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
