from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable


class ScraperError(Exception):
    pass


@dataclass
class ScrapeRequest:
    keywords: list[str]
    limit_per_keyword: int = 10


class BaseScraper(ABC):
    platform: str

    @abstractmethod
    def scrape(self, request: ScrapeRequest) -> Iterable[dict]:
        raise NotImplementedError
