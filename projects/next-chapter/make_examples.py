"""Save real Next Chapter conversations for the Projects page.

Runs the IST 688 class app's own chat (FinalProject in the class folder) once
for each set question below, as a grown-up with no age setting, and saves
exactly what it said and which books it picked to examples.json. The site only
reads that file: it never calls OpenAI.

    uv run --directory ~/Documents/ist688/app1 python ~/Downloads/ms-eportfolio/projects/next-chapter/make_examples.py

It uses the class app's folder, its packages and its OpenAI key (read from its
.streamlit/secrets.toml, never printed), about 1-2 cents per question. Run it
again to refresh the examples or after changing the questions.

Covers come from Open Library. When it has no cover for a book's ISBN, another
edition's cover is used. To check covers again without asking OpenAI anything:

    uv run --directory ~/Documents/ist688/app1 python ~/Downloads/ms-eportfolio/projects/next-chapter/make_examples.py --covers
"""

import json
import logging
import sys
import tomllib
from datetime import date
from pathlib import Path

CLASS_APP = Path.home() / "Documents" / "ist688" / "app1"
OUT = Path(__file__).parent / "examples.json"

# The set questions visitors see, in a grown-up's words
EXAMPLES = [
    {"id": "niece", "label": "A gift for a niece who loves soccer",
     "prompt": "I'm looking for a book to gift my niece. She's 9 and loves soccer."},
    {"id": "big-sister", "label": "A new big sister",
     "prompt": "My friend's 4-year-old is about to become a big sister. What book could I give the family?"},
]

sys.path.insert(0, str(CLASS_APP / "FinalProject"))
logging.getLogger("streamlit").setLevel(logging.ERROR)  # quiet "no runtime" notes from the caches

import chat_engine  # noqa: E402
import requests  # noqa: E402
import search_index  # noqa: E402
from openai import OpenAI  # noqa: E402

HEADERS = {"User-Agent": "NextChapterCatalog/0.1 (IST 688 class project)"}


def cover(book):
    """A cover image address for the book card, or "" if Open Library has none.
    Open Library sends a blank image for an ISBN it has no cover for, unless asked
    with default=false; then it says "not found" and another edition's cover is tried."""
    if book.get("isbn13"):
        url = f"https://covers.openlibrary.org/b/isbn/{book['isbn13']}-M.jpg"
        if requests.head(url + "?default=false", headers=HEADERS, timeout=10, allow_redirects=True).ok:
            return url
    lead_author = book["authors"].split(",")[0].strip()
    found = requests.get("https://openlibrary.org/search.json", headers=HEADERS, timeout=10,
                         params={"title": book["title"], "author": lead_author, "fields": "cover_i", "limit": 5})
    ids = [d["cover_i"] for d in found.json().get("docs", []) if d.get("cover_i")] if found.ok else []
    return f"https://covers.openlibrary.org/b/id/{ids[0]}-M.jpg" if ids else ""


def refresh_covers():
    saved = json.loads(OUT.read_text(encoding="utf-8"))
    for example in saved["examples"]:
        for book in example["books"]:
            book["cover"] = cover(book)
            print(f"{book['title']}: {book['cover'] or 'no cover'}", flush=True)
    OUT.write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    if "--covers" in sys.argv:
        refresh_covers()
        return
    key = tomllib.loads((CLASS_APP / ".streamlit" / "secrets.toml").read_text(encoding="utf-8"))["OPENAI_API_KEY"]
    client = OpenAI(api_key=key)
    settings = {"age": None, "limits": [], "simple": False, "profile_notes": ""}  # a grown-up, nothing saved
    saved = {"made": date.today().isoformat(), "model": chat_engine.CHAT_MODEL, "examples": []}
    for example in EXAMPLES:
        print(f"Asking: {example['prompt']}", flush=True)
        reply = chat_engine.answer(client, chat_engine.CHAT_MODEL, key, [{"role": "user", "content": example["prompt"]}],
                                   settings, exclude_ids=())
        saved["examples"].append({
            **example,
            "reply": reply["content"],
            "removed_titles": reply["removed_titles"],
            "searches": [{"request": s["request"], "ages": [search_index.AGE_BANDS[b] for b in s["age_bands"]]}
                         for s in reply["searches"]],
            "books": [{"title": b["title"], "authors": b["authors"], "age": search_index.AGE_BANDS[b["age_band"]],
                       "genres": b["genres"], "reason": b.get("reason", ""), "isbn13": b.get("isbn13", ""),
                       "content_notes": b.get("content_notes", ""), "award": bool(b.get("has_award")),
                       "borrow_online": bool((b.get("library") or {}).get("online"))}
                      for b in reply["books"]],
        })
        print(f"  {len(reply['books'])} books: {', '.join(b['title'] for b in reply['books'])}", flush=True)
    OUT.write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    refresh_covers()
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()
