# Bedtime Book Finder: An Open Library API Quickstart

## What you'll build
Bedtime can be rough when you've read through all of your books. Lucky for you, the Internet Archive runs Open Library, a free, open book catalog.

By the end of this quickstart you'll have a small Python tool that takes a topic, like dragons or unicorns, and suggests picture books. Ask it for a surprise and discover a new book. No API key needed.

You'll write three files:

- `first_request.py`: An initial API call that searches and lists books for a keyword.
- `openlibrary.py`: A reusable module that hides the API details behind a `Book` object.
- `bedtime.py`: A command-line tool that lists picture books for a topic or picks one at random.

## Before you start
Some prerequisites before you get going:

- **Python 3.10 or later**: Check with `python3 --version`.
- **Basic Python**: You should be comfortable with functions, dictionaries, lists, and `for` loops.
- **`requests` library**: Install with `python3 -m install requests`.

## How Open Library is organized
Open Library is a free online catalog of books run by the nonprofit Internet Archive. It works like a wiki: volunteers add or correct records, and each book has a page with its authors, subjects, and cover. The same data is open to developers through simple web APIs.

You'll use three parts of Open Library:

| API | Function | Example URL |
| --- | --- | --- |
| [Search](https://openlibrary.org/dev/docs/api/search) | Finds works by keyword, title, author, or subject | `https://openlibrary.org/search.json?q=monster+trucks` |
| [Works](https://openlibrary.org/dev/docs/api/books#:~:text=works%20and%20editions.-,Works%20API,-Work%20pages%20on) | Returns one work's full record, including its description | `https://openlibrary.org/works/OL16263000W.json |
| [Covers](https://openlibrary.org/dev/docs/api/covers) | Serves cover images by cover ID | `https://openlibrary.org/b/id/8085856-M.jpg` |

> [!NOTE]
> Be a courteous library patron. Send a `User-Agent` header that names your app and gives a contact address. Keep to about one request per second. Open Library is build for app like this one, not for bulk downloads. See [Open Library usage guidelines](https://openlibrary.org/developers/api).

## Step 1: Run your first search
The Search API needs one parameter, `q`, and the words to search for. The `fields` parameter keeps the response small by only asking for what you'll use.
