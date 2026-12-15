"""The Projects page's scroll scenes, drawn from Divya's drawings.

    import project_scenes
    project_scenes.render(project, number, total, skip=["Try it"])

Each project is a scene: its drawing, with the program outcomes it shows under it (a drawn piece in
each outcome's colour; tap one for how the project shows it), beside its write-up. The write-up is
split into points, one per section; each has a hand-drawn bubble with the section's heading. As the
page scrolls, each bubble flies out of the drawing to its place and its text fades in
(ui-scrapbook/custom-features/project-scenes.js). On wide screens the drawing stays in view while
the write-up scrolls past.

Drawings live in assets/scenes/ (see DRAWINGS.md there). Each drawing is an ink layer (black lines
the page shows in its text colour, so they turn cream on the dark page) with, optionally, a colour
layer used as it is and, for the outcome pieces, a fill layer the page paints in the outcome's colour:
    <name>-ink.webp, <name>-color.webp, <name>-fill.webp   (webp, png or svg)
A file of Divya's in assets/scenes/ wins over the stand-in of the same name in assets/scenes/stand-ins/.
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

ART = Path(__file__).resolve().parent / "assets" / "scenes"
STAND_INS = ART / "stand-ins"
TYPES = (".webp", ".png", ".svg")
PIECE = {1: "data", 2: "action", 3: "model", 4: "code", 5: "communicate", 6: "ethics"}

# Where the bubbles come out of each drawing, as shares of its width and height.
ORIGINS = {
    "dog": (0.55, 0.6),      # the middle of the "What time should we go on a walk?" bubble
    "food": (0.5, 0.28),     # the grocery bags on the tables
    "books": (0.32, 0.55),   # the middle of the book stack
    "chopped": (0.5, 0.45),  # the cutting board (only used if the Projects page shows it again)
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
        return self.names.setdefault(path, f"p-img-{path.parent.name}-{path.stem}")

    def css(self) -> str:
        return "".join(f'.{name}{{--img:url("{fx.data_uri(path)}")}}' for path, name in self.names.items())


# Drawings whose lines stay black on the dark page too, instead of turning cream with the text:
# drawn on a light surface (the cutting board), where cream lines would wash out.
DARK_INK = {"chopped"}


def drawing(images: _Images, ink: Path | None, colour: Path | None, fill: Path | None, dark_ink: bool = False) -> str:
    first = ink or colour or fill
    if not first:
        return ""
    parts = [f'<span class="p-draw__{kind} {images(path)}"></span>'
             for kind, path in (("color", colour), ("fill", fill), ("ink", ink)) if path]
    dark = " p-draw--dark-ink" if dark_ink else ""
    return f'<span class="p-draw{dark}" style="aspect-ratio:{_ratio(first)}">{"".join(parts)}</span>'


def piece(images: _Images, scene: str, number: int) -> str:
    """An outcome's drawn piece; a numbered circle in its colour if there is no drawing yet."""
    slug = f"{number}-{PIECE[number]}"
    drawn = drawing(images, *layers(f"{scene}-{slug}", f"piece-{slug}"))
    return drawn or f'<span class="p-piece__dot">{number}</span>'


def outcomes(images: _Images, project: content.Project) -> str:
    items = []
    for number, sentence in sorted(project.outcomes.items()):
        o = content.OUTCOME[number]
        items.append(
            f'<details class="p-oc" style="--oc:{o.color};--oi:{o.ink}"><summary>'
            f'<span class="p-oc__piece">{piece(images, project.scene, number)}</span>'
            f'<span class="p-oc__name"><b>{number}</b>{escape(o.short)}</span></summary>'
            f'<p class="p-oc__how">{escape(sentence)}</p></details>')
    return ('<div class="p-scene__outcomes"><p class="p-kicker">Program outcomes it shows · tap one</p>'
            f'<div class="p-oc__grid">{"".join(items)}</div></div>')


def point(section: content.Section) -> str:
    text = "".join(f"<p>{escape(t)}</p>" for t in section.paragraphs)
    if section.bullets:
        text += "<ul>" + "".join(f"<li>{escape(b)}</li>" for b in section.bullets) + "</ul>"
    return (f'<li class="p-point"><div class="p-bubble"><span>{escape(section.heading)}</span></div>'
            f'<div class="p-point__text">{text}</div></li>')


_CSS = """
<style>
  .p-draw { position: relative; display: block; width: 100%; }
  .p-draw > span { position: absolute; inset: 0; }
  .p-draw__color { background: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill, .p-draw__ink { -webkit-mask: var(--img) center / 100% 100% no-repeat; mask: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill { background: var(--oc, currentColor); }
  .p-draw__ink { background: currentColor; }
  .p-draw--dark-ink .p-draw__ink { background: #000; }

  /* A project: a clear start, then the drawing (kept in view on wide screens) beside the write-up */
  .p-scene { scroll-margin-top: 1rem; border-top: 3px solid currentColor; padding-top: 1.6rem; margin-top: 4.5rem; }
  .p-scene h2 { font-size: clamp(2.4rem, 5.5vw, 3.6rem); margin: .2rem 0 .15rem; padding: 0; line-height: 1.02; }
  .p-scene .p-sub { font-family: "Rubik", sans-serif; font-size: 1rem; opacity: .85; margin: 0 0 .3rem; }
  .p-scene__body { display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); align-items: start;
                   gap: clamp(1.5rem, 4vw, 3.5rem); margin: 1.6rem 0 0; }
  .p-scene__side { position: sticky; top: 1.2rem; }
  .p-scene__art { display: block; width: 100%; max-width: 28rem; margin: 0 auto; }

  /* The outcomes under the drawing */
  .p-scene__outcomes { margin: 1.2rem 0 0; }
  .p-oc__grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(11.5rem, 1fr)); gap: .15rem .8rem; margin-top: .4rem; }
  .p-oc summary { list-style: none; display: flex; align-items: center; gap: .45rem; cursor: pointer; }
  .p-oc summary::-webkit-details-marker { display: none; }
  .p-oc__piece { flex: none; width: 2.6rem; }
  .p-oc__name { font-family: "Rubik", sans-serif; font-size: .9rem; font-weight: 500; line-height: 1.1; }
  .p-oc__name b { display: inline-grid; place-items: center; width: 1.45em; height: 1.45em; margin-right: .35em;
                  border-radius: 50%; background: var(--oc); color: var(--oi, #000); font-size: .8em; font-weight: 700; }
  .p-oc[open] { grid-column: 1 / -1; }
  .p-oc__how { font-family: "Neat Handwriting", "Rubik", sans-serif; font-size: 1.15rem; line-height: 1.25;
               margin: .1rem 0 .5rem 3.05rem; border-left: 4px solid var(--oc); padding-left: .6rem; }
  .p-piece__dot { display: grid; place-items: center; width: 100%; aspect-ratio: 1; border-radius: 50%; background: var(--oc);
                  color: var(--oi, #000); font-family: "Rubik", sans-serif; font-weight: 700; }

  /* The write-up: a bubble with each heading, the text under it */
  .p-scene__points { list-style: none; margin: 0; padding: 0; display: grid; gap: 2.2rem; }
  .p-point { margin: 0; }
  .p-bubble { position: relative; display: inline-flex; align-items: center; justify-content: center;
              min-width: 11rem; min-height: 4.2rem; padding: .7rem 2rem .8rem; will-change: transform; }
  .p-bubble::before { content: ""; position: absolute; inset: 0; background: currentColor; pointer-events: none;
                      -webkit-mask: var(--bubble) center / 100% 100% no-repeat; mask: var(--bubble) center / 100% 100% no-repeat; }
  .p-bubble span { font-family: "Neat Handwriting", "Rubik", sans-serif; font-size: 1.75rem; line-height: 1; }
  .p-point__text { margin: .5rem 0 0 .4rem; }
  .p-point__text p, .p-point__text li { font-family: "Neat Handwriting", "Rubik", sans-serif; font-size: 1.35rem; line-height: 1.32; }
  .p-point__text p { margin: 0 0 .6rem; }
  .p-point__text ul { margin: 0; padding-left: 1.2rem; }
  .p-point__text li { margin: 0 0 .45rem; }

  @media (max-width: 760px) {
    .p-scene__body { grid-template-columns: minmax(0, 1fr); }
    .p-scene__side { position: static; }
    .p-scene__art { max-width: 20rem; }
    .p-oc__grid { grid-template-columns: 1fr 1fr; }
    .p-oc__piece { width: 2.2rem; }
    .p-oc__name { font-size: .8rem; }
    .p-oc__how { margin-left: 0; }
    .p-bubble span { font-size: 1.5rem; }
    .p-point__text p, .p-point__text li { font-size: 1.2rem; }
  }
</style>
"""


def render(project: content.Project, number: int, total: int, skip: tuple[str, ...] = ()) -> None:
    """One project's scene. Sections whose heading is in `skip` are left out (app.py shows them elsewhere)."""
    images = _Images()
    tags = "".join(f'<span class="p-tag">{escape(c)}</span>' for c in project.courses)
    credit = f'<p class="p-sub">{escape(project.credit)}</p>' if project.credit else ""
    art = (drawing(images, *layers(f"{project.scene}-scene"), dark_ink=project.scene in DARK_INK)
           if project.scene and project.scene_art else "")
    side = f'<div class="p-scene__side"><div class="p-scene__art">{art}</div>{outcomes(images, project)}</div>'
    points = "".join(point(s) for s in project.sections if s.heading not in skip)
    ox, oy = ORIGINS.get(project.scene, (0.5, 0.5))
    markup = (
        f'<section class="p-scene" id="{project.id}" data-scene data-origin="{ox},{oy}">'
        f'<p class="p-kicker">Project {number} of {total}</p><div>{tags}</div><h2>{escape(project.title)}</h2>'
        f'<p class="p-sub">{escape(project.subtitle)}</p>{credit}'
        f'<div class="p-scene__body">{side}<ol class="p-scene__points">{points}</ol></div></section>')
    bubble = _file(ART, "bubble") or _file(STAND_INS, "bubble")
    extra_css = images.css() + (f'.p-bubble{{--bubble:url("{fx.data_uri(bubble)}")}}' if bubble else "")
    start = "(window.PortfolioScenes || (window.PortfolioScenes = PortfolioScenes)).initAll();"
    st.html(_CSS.replace("</style>", extra_css + "</style>") + f'<div class="p-wrap">{markup}</div>'
            + fx._script(["custom-features/project-scenes.js"], start), unsafe_allow_javascript=True)
