"""Next Chapter "See it in use": real conversations with the book app, set ahead of time.

    import next_chapter_examples
    next_chapter_examples.render()

The Next Chapter app isn't online for visitors (it runs on an OpenAI key), so the Projects page shows what it
does instead: each example is one set question and the app's real reply, with the book cards it picked. They
come from projects/next-chapter/examples.json, which make_examples.py in that folder saves by running the class
app. Visitors pick an example and scroll through it; nothing here calls OpenAI.
"""

from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path

import streamlit as st

EXAMPLES_FILE = Path(__file__).parent / "projects" / "next-chapter" / "examples.json"

_CSS = """
<style>
  .nc-intro { margin: .3rem 0 .2rem; }
  .nc-chat { max-height: 620px; overflow-y: auto; overscroll-behavior: contain; border: 1px solid currentColor;
             border-radius: 14px; padding: .4rem 1rem 1rem; font-family: "Rubik", sans-serif; font-size: 1rem;
             line-height: 1.45; }
  .nc-msg { display: flex; gap: .6rem; align-items: flex-start; margin: .9rem 0 0; }
  .nc-msg--you { flex-direction: row-reverse; }
  .nc-avatar { flex: none; display: grid; place-items: center; width: 2rem; height: 2rem; border-radius: 50%;
               border: 1px solid currentColor; font-size: .75rem; font-weight: 600; }
  .nc-bubble { max-width: 82%; padding: .6rem .9rem; border-radius: 16px; }
  .nc-bubble p { margin: 0 0 .4rem; font: inherit; }
  .nc-bubble p:last-child { margin: 0; }
  .nc-msg--you .nc-bubble { background: color-mix(in srgb, currentColor 13%, transparent); border-top-right-radius: 4px; }
  .nc-msg--app .nc-bubble { border: 1px solid currentColor; border-top-left-radius: 4px; }
  .nc-search { font-size: .85rem; opacity: .8; margin: .5rem 0 0 2.6rem; }
  .nc-cards { display: grid; gap: .6rem; margin: .6rem 0 0 2.6rem; }
  .nc-card { display: grid; grid-template-columns: 62px 1fr; gap: .85rem; border: 1px solid currentColor;
             border-radius: 12px; padding: .65rem .8rem; }
  .nc-card img { width: 62px; height: 92px; object-fit: cover; border-radius: 4px;
                 background: color-mix(in srgb, currentColor 10%, transparent); }
  .nc-nocover { display: grid; place-items: center; width: 62px; height: 92px; border-radius: 4px; font-size: 1.6rem;
                border: 1px dashed currentColor; }
  .nc-card h4 { font-family: "Rubik", sans-serif; font-weight: 600; font-size: 1.02rem; line-height: 1.25; margin: 0;
                padding: 0; color: inherit; }
  .nc-card .nc-by { font-size: .88rem; opacity: .8; }
  .nc-card .nc-why { font-style: italic; margin: .3rem 0; }
  .nc-card .nc-meta { font-size: .8rem; opacity: .8; }
  .nc-foot { font-family: "Rubik", sans-serif; font-size: .85rem; opacity: .75; margin: .7rem 0 0; }

  /* The example picker: Streamlit's tabs drawn as pill buttons, so it's clear they can be clicked. The one
     showing is filled in; the other is an outline that fills lightly and underlines on hover. */
  .st-key-nc-examples { --nc-ink: #f2ead3; --nc-paper: #000; }
  :root[data-site-theme="light"] .st-key-nc-examples { --nc-ink: #000; --nc-paper: #f2ead3; }
  .st-key-nc-examples [role="tablist"] { display: flex; flex-wrap: wrap; gap: .6rem; border: none; box-shadow: none;
                                         padding: .2rem 0 .5rem; overflow: visible; }
  .st-key-nc-examples [data-testid="stTab"] { height: auto; padding: .5rem 1.05rem; border: 2px solid var(--nc-ink);
                                              border-radius: 999px; color: var(--nc-ink); background: transparent;
                                              cursor: pointer; transition: background .15s; }
  .st-key-nc-examples [data-testid="stTab"] p { font-family: "Rubik", sans-serif; font-size: .95rem; font-weight: 600;
                                                line-height: 1.2; margin: 0; color: inherit; }
  /* Beats the light theme's black text on every Streamlit text block (site_effects.py), so the label follows the pill. */
  :root .stApp .st-key-nc-examples [data-testid="stTab"] [data-testid="stMarkdownContainer"] { color: inherit; }
  .st-key-nc-examples [data-testid="stTab"][aria-selected="false"]:hover {
    background: color-mix(in srgb, var(--nc-ink) 14%, transparent); }
  .st-key-nc-examples [data-testid="stTab"][aria-selected="false"]:hover p { text-decoration: underline;
                                                                             text-underline-offset: .2em; }
  .st-key-nc-examples [data-testid="stTab"][aria-selected="true"] { background: var(--nc-ink); color: var(--nc-paper); }
  .st-key-nc-examples [data-testid="stTab"]:focus-visible { outline: 2px solid var(--nc-ink); outline-offset: 3px; }
  .st-key-nc-examples .react-aria-SelectionIndicator,
  .st-key-nc-examples [role="tablist"]::after { display: none; }
  @media (max-width: 640px) {
    .nc-bubble { max-width: 100%; }
    .nc-search, .nc-cards { margin-left: 0; }
  }
</style>
"""


def load() -> dict | None:
    return json.loads(EXAMPLES_FILE.read_text(encoding="utf-8")) if EXAMPLES_FILE.exists() else None


def _inline(text: str) -> str:
    """The app's reply is Markdown: **titles** in bold, *notes* in italics, ~~crossed-out~~ titles."""
    text = escape(text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", text)


def _reply(text: str) -> str:
    return "".join(f"<p>{_inline(part)}</p>" for part in re.split(r"\n\s*\n", text.strip()) if part.strip())


def _card(book: dict) -> str:
    cover = (f'<img src="{escape(book["cover"])}" alt="" loading="lazy">' if book.get("cover")
             else '<span class="nc-nocover" aria-hidden="true">📕</span>')
    award = " 🏅" if book.get("award") else ""
    why = f'<p class="nc-why">{escape(book["reason"])}</p>' if book.get("reason") else ""
    meta = [book["age"], book.get("genres", "")]
    if book.get("content_notes"):
        meta.append(f"content notes: {book['content_notes']}")
    if book.get("borrow_online"):
        meta.append("free to borrow online")
    return (f'<div class="nc-card">{cover}<div><h4>{escape(book["title"])}{award}</h4>'
            f'<div class="nc-by">{escape(book["authors"])}</div>{why}'
            f'<div class="nc-meta">{escape(" · ".join(m for m in meta if m))}</div></div></div>')


def conversation(example: dict) -> str:
    """One example as a chat: the set question, the reply, what it searched for, and the book cards."""
    searches = "".join(
        f'<p class="nc-search">🔍 Searched the catalog for “{escape(s["request"])}” · '
        f'{escape(" and ".join(s["ages"]) or "all ages")}</p>' for s in example.get("searches", []))
    cards = "".join(_card(b) for b in example.get("books", []))
    return (f'<div class="nc-chat" tabindex="0" aria-label="{escape(example["label"])}">'
            f'<div class="nc-msg nc-msg--you"><span class="nc-avatar">You</span>'
            f'<div class="nc-bubble"><p>{escape(example["prompt"])}</p></div></div>'
            f'<div class="nc-msg nc-msg--app"><span class="nc-avatar" aria-hidden="true">📚</span>'
            f'<div class="nc-bubble">{_reply(example["reply"])}</div></div>'
            f'{searches}<div class="nc-cards">{cards}</div></div>')


def render() -> None:
    data = load()
    if not data:
        return
    made = date.fromisoformat(data["made"])
    st.html(_CSS + '<div class="p-wrap"><p class="p-text nc-intro">Real conversations with Next Chapter. Each '
            'question was set ahead of time, and the reply is exactly what the app said, with the books it '
            'picked. Pick one and scroll through it.</p></div>')
    with st.container(key="nc-examples"):
        for tab, example in zip(st.tabs([e["label"] for e in data["examples"]]), data["examples"]):
            with tab:
                st.html(_CSS + '<div class="p-wrap">' + conversation(example) + "</div>")
    st.html(f'<div class="p-wrap"><p class="nc-foot">Saved {made:%B} {made.day}, {made.year}, from the class version '
            f'of the app ({escape(data["model"])}, a grown-up with no age setting).</p></div>')
