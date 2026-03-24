from __future__ import annotations

import re

PH_LOCATION_TERMS = [
    'manila',
    'quezon city',
    'makati',
    'pasig',
    'taguig',
    'pasay',
    'caloocan',
    'paranaque',
    'las pinas',
    'muntinlupa',
    'marikina',
    'cebu',
    'cebu city',
    'davao',
    'davao city',
    'iloilo',
    'bacolod',
    'cagayan de oro',
    'zamboanga',
    'general santos',
    'philippines',
    'pilipinas',
    'ph',
]


def infer_ph_location(*parts: str | None) -> str | None:
    blob = ' '.join(p or '' for p in parts).lower()
    if not blob.strip():
        return None

    hits: list[str] = []
    for term in PH_LOCATION_TERMS:
        pattern = r'\b' + re.escape(term) + r'\b'
        if re.search(pattern, blob):
            hits.append(term.title())

    if hits:
        return '; '.join(dict.fromkeys(hits))
    return None
