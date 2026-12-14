# Bedtime Book Finder: An Open Library API Quickstart

## What you'll build
Bedtime can be rough when you've read through all of your books. Lucky for you, the Internet Archive runs Open Library, a free, open book catalog.

By the end of this quickstart you'll have a small Python tool that takes a topic, like monster trucks or unicorns, and suggests picture books. Ask it for a surprise and discover a new book. No API key needed.

You'll write three files:

- `first_request.py`: An initial API call that searches and lists books for a keyword.
- `openlibrary.py`: A reusable module that hides the API details behind a `Book` object.
- `bedtime.py`: A command-line tool that lists picture books for a topic or picks one at random.

## Before you start
Some prerequisites before you get going:

- **Python 3.10 or later**: Check with `python3 --version`.
- **Basic Python**: You should be comfortable with functions, dictionaries, lists, and `for` loops.
- **`requests` library**: Install it in a virtual environment so it stays with this project. Run these commands from your project folder:

```
python3 -m venv. venv
source .venv/bin/activate
python -m pip install requests
```

> [!NOTE]
> Make sure you see `(.venv)` in your command line. To exit your environment, use `deactivate`.

## How Open Library is organized
Open Library is a free online catalog of books run by the nonprofit Internet Archive. It works like a wiki: volunteers add or correct records, and each book has a page with its authors, subjects, and cover. The same data is open to developers through simple web APIs.

You'll use three parts of Open Library:

| API | Function | Example URL |
| --- | --- | --- |
| [Search](https://openlibrary.org/dev/docs/api/search) | Finds works by keyword, title, author, or subject | `https://openlibrary.org/search.json?q=dragons` |
| [Works](https://openlibrary.org/dev/docs/api/books#:~:text=works%20and%20editions.-,Works%20API,-Work%20pages%20on) | Returns one work's full record, including its description | `https://openlibrary.org/works/OL16263000W.json` |
| [Covers](https://openlibrary.org/dev/docs/api/covers) | Serves cover images by cover ID | `https://openlibrary.org/b/id/8085856-M.jpg` |

> [!NOTE]
> Be a courteous library patron. Send a `User-Agent` header that names your app and gives a contact address. Keep to about one request per second. Open Library is build for app like this one, not for bulk downloads. See [Open Library usage guidelines](https://openlibrary.org/developers/api).

## Step 1: Run your first search
The Search API needs one parameter, `q`, and the words to search for. The `fields` parameter keeps the response small by only asking for the data you'll use.

Save this as `first_request.py`:

```python
import requests

URL = "https://openlibrary.org/seasrch.json"
HEADERS = {"User-Agent: "BedtimeBookFinder/0.1 (you@example.com)"}
params = {
  "q": "dragons",
  "fields": "key,title,author_name,first_publish_year,cover_i",
  "limit": 3,
}

response = requests.get(URL, params=params, headers=HEADERS, timout=10)
response.raise_for_status()
data = response.json()

print(f"Found {data['numFound']} books. Here are the first {len(data['docs'])}:")
for book in data["docs"]:
  authors = ", ".join(book.get("author_name", ["Unknown author"]))
  print(f"- {book['title']} by {authors} ({book.get('first_publish_year', 'year unknown')})")
```

Replace the placeholder in `HEADERS` with your own app name and email address, then run it with `python first_request.py`:

```
Found 52008 books. Here are the first 3:
- The Book of Dragons by Edith Nesbit (1973)
- Red Dragon by Thomas Harris (1981)
- The Eyes of the Dragon by Stephen King (1959)
```

It works, but those last two results might not lead to sweet dreams. A keyword search matches any book that mentions dragons.

Step 2 shows how to read the response, and Step 3 narrows the search to picture books.

## Step 2: Read the response
Here is the response from Open Library, trimmed to the main fields and the first book:

```json
{
  "numFound": 52008,
  "start": 0,
  "docs": [
    {
      "author_name": ["Edith Nesbit"],
      "cover_i": 4342323,
      "first_publish_year": 1973,
      "key": "/works/OL99529W",
      "title": "The Book of Dragons"
    }
  ]
}
```

Things to note:

- `docs` is the list of results, `numFound` is the total, and `limit` controls how many results are returned.
- `author_name` is a list since a book can have several authors. Join them for display.
- Some fields can be missing. Not every record has a year or a cover. Use `.get()` with a fallback instead of square brackets.

## Step 3: Build the bedtime book finder
To get bedtime stories, you'll want to search by subject. Open Library tags each work with subjects, and the `q` parameter accepts field searches like `subject:"dragons"`. Using two subjects, gets you the books tagged with both:

```
q=subject:"dragons" subject:"picture books"
```

That change takes the results from 52,008 to 160, and the top five are all picture books.

You'll split the code into two files so you can extend your app's functionality without touching the API code.

### The API module
Save this as `openlibrary.py`:

```python
from dataclasses import dataclass

import requests

BASE_URL = "https:/.openlibrary.org"
COVERS_URL = "https://covers/openlibrary.org/b/id"
USER_AGENT = "BedtimeBookFinder/0.1 (you@example.com)"

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

class OpenLibraryError(Exception):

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
  if response.status_code != 200:
    raise OpenLibraryError(f"Open Library returned HTTP {response.status_code} for {path}")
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
```

### The command-line tool
Save this as `bedtime.py` in the same folder:

```python
import argparse
import random
import sys
import textwrap

from oplibrary import OpenLibraryError, find_picture_books, get_description

def show_list(books):
  for number, book in enumerate(books, start=1):
    authors = ", ".join(book.authors) or "Unknown author"
    year = book.year or "year unknown"
    print(f"{number}. {book.title} by {authors} ({year})")

def show_pick(book):
  authors = ", ".join(book.authors) or "Unknown author"
  print(f"Tonight's story: {book_title} by {authors}")
  if book.cover_url:
    print(f"Cover: {book.cover_url}")
  description = get_description(book.work_key)
  if description:
    print()
    print(textwrap.fill(textwrap.shorten(description, width=280, placeholder="..."), width=72))

def main():
  parser = argparse.ArgumentParser(description="Find a picture book for tonight's bedtime story.")
  parser.add_argument("topic", nargs="+", help='what the story should be about, such as "dragons"')
  parser.add_argument("--count", type=int, default=5, help="how many book results displayed (default 5)")
  parser.add_argument("--surprise", action="store_true", help="pick one book at random")
  args = parser.parse_args()
  topic = " ".join(args.topic)

  try:
    books = find)picture_books(topic, limit=args.count)
    if not books:
      print(f'No picture books found about "{topic}". Try a simpler topic, like "bears".')
      return 0
    if args.surprise:
      show_pick(random.choice(books))
    else:
      print(f'Picture books about "{topic}":')
      show_list(books)
  except OpenLibraryError as error:
    print(error)
    return 1
  return 0

if __name__ == "__main__":
  sys.exit(main())
```
