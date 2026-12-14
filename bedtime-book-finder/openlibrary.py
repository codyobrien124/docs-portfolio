from dataclasses import dataclass

import requests

BASE_URL = "https://openlibrary.org"
COVERS_URL = "https://covers.openlibrary.org/b/id"
USER_AGENT = "BedtimeBookFinder/0.1 (codyobrien124@gmail.com)"

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

class OpenLibraryError(Exception):
    pass
@dataclass
class Book:
    title: str
    authors: list
    year: int | None
    work_key: str
    cover_url: str | None

def _get_json(path, params=None):
    try:
        response = session.get(f"{BASE_URL}{path}", params=params, timeout=10)
    except requests.exceptions.RequestException as error:
        raise OpenLibraryError(f"Couldn't reach Open Library: {error}") from error
    return response.json()

def cover_url(cover_id, size="M"):
    return f"{COVERS_URL}/{cover_id}-{size}.jpg" if cover_id else None

def find_picture_books(topic, limit=5):
    params = {
        "q": f'subject:"{topic}" subject:"picture books"',
        "fields": "key,title,author_name,first_publish_year,cover_i",
        "limit": limit,
    }
    data = _get_json("/search.json", params)
    return [
        Book(
            title=doc["title"],
            authors=list(dict.fromkeys(doc.get("author_name", []))),
            year=doc.get("first_publish_year"),
            work_key=doc["key"],
            cover_url=cover_url(doc.get("cover_i")),
        )
        for doc in data["docs"]
    ]

def get_description(work_key):
    work = _get_json(f"{work_key}.json")
    description = work.get("description")
    if isinstance(description, dict):
        description = description.get("value")
    return description