from app.scrapers.base import ScraperError
from app.scrapers.facebook_scraper import FacebookScraper
from app.scrapers.threads_scraper import ThreadsScraper
from app.scrapers.x_scraper import XScraper
from app.scrapers.youtube_scraper import YouTubeScraper

SCRAPERS = {
    'x': XScraper,
    'youtube': YouTubeScraper,
    'facebook': FacebookScraper,
    'threads': ThreadsScraper,
}

__all__ = ['SCRAPERS', 'ScraperError']
