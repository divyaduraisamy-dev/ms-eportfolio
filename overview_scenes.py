"""The Overview's scroll scenes and the six-outcome key, drawn from Divya's drawings.

    import overview_scenes
    overview_scenes.render()

Each project with a `scene` gets one scene: its drawing (click it to open the full project) beside a
speech bubble for every outcome it shows. As the page scrolls, each outcome's drawn piece travels out
of the drawing to its bubble (ui-scrapbook/custom-features/overview-scenes.js).

Drawings live in assets/overview/ (see DRAWINGS.md there). Each drawing is an ink layer (black lines
the page shows in its text colour, so they turn cream on the dark page) with, optionally, a colour
layer used as it is and, for the outcome pieces, a fill layer the page paints in the outcome's colour:
    <name>-ink.webp, <name>-color.webp, <name>-fill.webp   (webp, png or svg)
A file of Divya's in assets/overview/ wins over the stand-in of the same name in assets/overview/stand-ins/.
For an outcome piece, the project's own (dog-1-data) wins over the shared one (piece-1-data).
"""

from __future__ import annotations

from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st
from PIL import Image

import portfolio_content as content
import site_effects as fx

ART = Path(__file__).resolve().parent / "assets" / "overview"
STAND_INS = ART / "stand-ins"
TYPES = (".webp", ".png", ".svg")
PIECE = {1: "data", 2: "action", 3: "model", 4: "code", 5: "communicate", 6: "ethics"}

# Where the pieces come out of each drawing, as shares of its width and height.
ORIGINS = {
    "dog": (0.55, 0.6),      # the middle of the "What time should we go on a walk?" bubble
    "food": (0.5, 0.28),     # the grocery bags on the tables
    "books": (0.32, 0.55),   # the middle of the book stack
    "recipe": (0.79, 0.29),  # the fish on the can
}


def _file(folder: Path, name: str) -> Path | None:
    for ext in TYPES:
        path = folder / f"{name}{ext}"
        if path.exists():
            return path
    return None


def layers(*names: str) -> tuple[Path | None, Path | None, Path | None]:
    """(ink, colour, fill) for the first of `names` that exists, Divya's files before stand-ins.

    A single picture without layers (name.png) is used as the colour layer, as it is.
    """
    for folder in (ART, STAND_INS):
        for name in names:
            ink = _file(folder, f"{name}-ink")
            if ink:
                return ink, _file(folder, f"{name}-color"), _file(folder, f"{name}-fill")
            whole = _file(folder, name)
            if whole:
                return None, whole, None
    return None, None, None


@lru_cache(maxsize=None)
def _ratio(path: Path) -> str:
    if path.suffix == ".svg":
        return "1 / 1"
    with Image.open(path) as picture:
        return f"{picture.width} / {picture.height}"


class _Images:
    """Each picture goes into the page once, as a CSS class, however often it's used."""

    def __init__(self) -> None:
        self.names: dict[Path, str] = {}

    def __call__(self, path: Path) -> str:
        return self.names.setdefault(path, f"p-img-{len(self.names)}")

    def css(self) -> str:
        return "".join(f'.{name}{{--img:url("{fx.data_uri(path)}")}}' for path, name in self.names.items())


def drawing(images: _Images, ink: Path | None, colour: Path | None, fill: Path | None) -> str:
    first = ink or colour or fill
    if not first:
        return ""
    parts = [f'<span class="p-draw__{kind} {images(path)}"></span>'
             for kind, path in (("color", colour), ("fill", fill), ("ink", ink)) if path]
    return f'<span class="p-draw" style="aspect-ratio:{_ratio(first)}">{"".join(parts)}</span>'


def outcome_style(number: int) -> str:
    o = content.OUTCOME[number]
    return f"--oc:{o.color};--oi:{o.ink}"


def piece(images: _Images, scene: str, number: int) -> str:
    """An outcome's drawn piece; a numbered circle in its colour if there is no drawing yet."""
    slug = f"{number}-{PIECE[number]}"
    drawn = drawing(images, *layers(f"{scene}-{slug}", f"piece-{slug}"))
    return drawn or f'<span class="p-piece__dot">{number}</span>'


def outcome_key(images: _Images) -> str:
    items = []
    for o in content.OUTCOMES:
        items.append(
            f'<details class="p-key__item" style="{outcome_style(o.number)}"><summary>'
            f'<span class="p-key__piece">{piece(images, "", o.number)}</span>'
            f'<span class="p-key__name"><b>{o.number}</b> {escape(o.short)}</span></summary>'
            f'<p class="p-official">{escape(o.official)}</p><p class="p-key__plain">{escape(o.plain)}</p></details>')
    return ('<section class="p-key"><h2>The six program outcomes</h2>'
            '<p class="p-key__hint">Tap one for the program\'s own wording.</p>'
            f'<div class="p-key__grid">{"".join(items)}</div></section>')


def scene(images: _Images, project: content.Project, flip: bool) -> str:
    ox, oy = ORIGINS.get(project.scene, (0.5, 0.5))
    tags = "".join(f'<span class="p-tag">{escape(c)}</span>' for c in project.courses)
    credit = f'<p class="p-sub">{escape(project.credit)}</p>' if project.credit else ""
    link = (f'href="projects#{project.id}" data-go-page="projects" data-go-section="{project.id}"')
    points = []
    for number, text in sorted(project.bubbles.items()):
        o = content.OUTCOME[number]
        points.append(
            f'<li class="p-point" style="{outcome_style(number)}">'
            f'<span class="p-piece">{piece(images, project.scene, number)}</span>'
            f'<div class="p-bubble"><span class="p-bubble__label">{number} · {escape(o.short)}</span>'
            f'<span class="p-bubble__text">{escape(text)}</span></div></li>')
    art = drawing(images, *layers(f"{project.scene}-scene"))
    return (
        f'<section class="p-scene{" p-scene--flip" if flip else ""}" id="scene-{project.id}" data-scene '
        f'data-origin="{ox},{oy}"><div class="p-scene__head"><div>{tags}</div><h2>{escape(project.title)}</h2>'
        f'<p class="p-sub">{escape(project.subtitle)}</p>{credit}</div>'
        f'<div class="p-scene__body"><a class="p-scene__art" {link} '
        f'aria-label="Read the full project: {escape(project.title)}">{art}</a>'
        f'<ul class="p-scene__points">{"".join(points)}</ul></div>'
        f'<a class="p-more" {link}>Read the full project →</a></section>')


_CSS = """
<style>
  .p-draw { position: relative; display: block; width: 100%; }
  .p-draw > span { position: absolute; inset: 0; }
  .p-draw__color { background: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill, .p-draw__ink { -webkit-mask: var(--img) center / 100% 100% no-repeat; mask: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill { background: var(--oc, currentColor); }
  .p-draw__ink { background: currentColor; }

  /* The six outcomes */
  .p-key { margin: 2.2rem 0 0; }
  .p-key h2 { font-size: clamp(2rem, 4.5vw, 2.8rem); margin: 0; padding: 0; line-height: 1.05; }
  .p-key__hint { font-family: "Rubik", sans-serif; font-size: .85rem; opacity: .75; margin: .2rem 0 .8rem; }
  .p-key__grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: .4rem 1.2rem; }
  .p-key__item summary { list-style: none; display: flex; align-items: center; gap: .6rem; cursor: pointer; }
  .p-key__item summary::-webkit-details-marker { display: none; }
  .p-key__piece { flex: none; width: 3.4rem; }
  .p-key__name { font-family: "Londrina Solid", sans-serif; font-size: 1.5rem; line-height: 1; }
  .p-key__name b { display: inline-grid; place-items: center; width: 1.5em; height: 1.5em; margin-right: .15em; border-radius: 50%;
                   background: var(--oc); color: var(--oi, #000); font: 700 .65em "Rubik", sans-serif; vertical-align: .2em; }
  .p-key__item[open] { padding-bottom: .5rem; }
  .p-key__item .p-official { font-family: "Rubik", sans-serif; font-size: .85rem; opacity: .8; margin: .2rem 0 .2rem 4rem; }
  .p-key__plain { font-family: "Neat Handwriting", "Rubik", sans-serif; font-size: 1.2rem; line-height: 1.25; margin: 0 0 0 4rem; }

  /* A scene: heading, then the drawing beside its bubbles (the other way round on every second one) */
  .p-scene { margin: 4.5rem 0 0; }
  .p-scene__head h2 { font-size: clamp(2.2rem, 5vw, 3.2rem); margin: .1rem 0 .1rem; padding: 0; line-height: 1.05; }
  .p-scene__head .p-sub { font-family: "Rubik", sans-serif; font-size: 1rem; opacity: .85; margin: 0 0 .4rem; }
  .p-scene__body { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); align-items: center;
                   gap: clamp(1.5rem, 4vw, 3.5rem); margin: 1rem 0 1.2rem; }
  .p-scene--flip .p-scene__art { order: 2; }
  .p-scene__art { display: block; width: 100%; max-width: 30rem; justify-self: center; color: inherit;
                  transition: transform .25s ease; }
  .p-scene__art:hover { transform: rotate(-1.5deg) scale(1.02); }
  .p-scene__points { list-style: none; margin: 0; padding: 0; display: grid; gap: .9rem; }
  .p-point { display: grid; grid-template-columns: 4.4rem minmax(0, 1fr); align-items: center; gap: .8rem; margin: 0; }
  .p-piece { display: block; width: 4.4rem; position: relative; z-index: 2; will-change: transform; }
  .p-piece__dot { display: grid; place-items: center; width: 100%; aspect-ratio: 1; border-radius: 50%; background: var(--oc);
                  color: var(--oi, #000); font-family: "Rubik", sans-serif; font-weight: 700; }
  .p-bubble { position: relative; max-width: 30rem; min-height: 4.8rem; padding: 1.05rem 1.9rem 1.05rem;
              display: flex; flex-direction: column; justify-content: center; }
  .p-bubble::before { content: ""; position: absolute; inset: 0; background: currentColor; pointer-events: none;
                      -webkit-mask: var(--bubble) center / 100% 100% no-repeat; mask: var(--bubble) center / 100% 100% no-repeat; }
  .p-bubble__label { font-family: "Rubik", sans-serif; font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; opacity: .8; }
  .p-bubble__text { font-family: "Neat Handwriting", "Rubik", sans-serif; font-size: 1.3rem; line-height: 1.2; }

  @media (max-width: 760px) {
    .p-scene__body { grid-template-columns: minmax(0, 1fr); }
    .p-scene--flip .p-scene__art { order: 0; }
    .p-scene__art { max-width: 22rem; }
    .p-point { grid-template-columns: 3.6rem minmax(0, 1fr); }
    .p-piece { width: 3.6rem; }
    .p-bubble { padding: 1.2rem 1.6rem 1.15rem; }
    .p-bubble__text { font-size: 1.15rem; }
  }
</style>
"""


def render() -> None:
    """The outcome key, then one scene per project that has one."""
    images = _Images()
    shown = [p for p in content.PROJECTS if p.scene]
    markup = outcome_key(images) + "".join(scene(images, p, i % 2 == 1) for i, p in enumerate(shown))
    bubble = _file(ART, "bubble") or _file(STAND_INS, "bubble")
    css = _CSS.replace("</style>", f'{images.css()}.p-bubble{{--bubble:url("{fx.data_uri(bubble)}")}}</style>' if bubble
                       else f"{images.css()}</style>")
    start = "(window.PortfolioScenes || (window.PortfolioScenes = PortfolioScenes)).initAll();"
    st.html(css + f'<div class="p-wrap">{markup}</div>'
            + fx._script(["custom-features/overview-scenes.js"], start), unsafe_allow_javascript=True)
