"""The Blog page: Divya's reflection on the program, with two slow, hand-drawn touches.

    import blog_page
    blog_page.render(draft_note_html)

- KOVU walks as you read: her drawing of herself walking KOVU (assets/scenes/walking-kovu-ink.webp)
  moves along the bottom of the screen as a reading progress line, and fades once the post is read.
- Drawings beside sections: a BlogSection with `drawing` gets that project's drawing in the margin,
  swaying slowly. Clicking it opens the project on the Projects page.

The words are BLOG_TITLE and BLOG in portfolio_content.py; the motion is
ui-scrapbook/custom-features/blog-motion.js. The drawings come through project_scenes, so a new
drawing saved in assets/scenes/ shows up here too.
"""

from __future__ import annotations

from html import escape

import streamlit as st

import portfolio_content as content
import project_scenes as scenes
import site_effects as fx

_CSS = """
<style>
  /* The layered drawings (the same rules as project_scenes.py: colour underneath, ink in the text colour on top) */
  .p-draw { position: relative; display: block; width: 100%; }
  .p-draw > span { position: absolute; inset: 0; }
  .p-draw__color { background: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill, .p-draw__ink { -webkit-mask: var(--img) center / 100% 100% no-repeat; mask: var(--img) center / 100% 100% no-repeat; }
  .p-draw__fill { background: var(--oc, currentColor); }
  .p-draw__ink { background: currentColor; }
  .p-draw--dark-ink .p-draw__ink { background: #000; }  /* project_scenes.DARK_INK: lines stay black */

  .b-post { max-width: 64rem; padding-bottom: 7rem; }
  .b-post .b-title { font-size: clamp(2.4rem, 5.5vw, 3.6rem); line-height: 1.02; margin: 1.4rem 0 .2rem; padding: 0; }
  .b-post .b-byline { font-family: "Rubik", sans-serif; font-size: .95rem; opacity: .8; margin: 0 0 1.2rem; }
  .b-post h2 { font-size: clamp(2rem, 4.5vw, 2.8rem); line-height: 1.05; margin: 2.8rem 0 .4rem; padding: 0; }
  .b-post h3 { font-size: clamp(1.5rem, 3vw, 1.9rem); line-height: 1.1; margin: 1.6rem 0 .3rem; padding: 0; }
  .b-text { max-width: 44rem; }
  .b-post .p-text { margin: 0 0 .8rem; }

  /* A section with a project drawing beside it: text on the left, the drawing in the right margin. */
  .b-drawn { display: grid; grid-template-columns: minmax(0, 44rem) minmax(0, 16rem); gap: clamp(1.5rem, 4vw, 3rem);
             align-items: start; }
  .b-fig { margin: 2.4rem 0 0; color: inherit; }
  .b-fig a { display: block; color: inherit; }
  .b-fig .p-draw { transform-origin: 50% 85%; animation: b-sway 8s ease-in-out infinite; }
  .b-drawn:nth-of-type(2n) .b-fig .p-draw { animation-duration: 9.5s; animation-delay: -3s; }
  .b-fig figcaption { font-family: "Rubik", sans-serif; font-size: .8rem; opacity: .75; text-align: center; margin-top: .5rem; }
  .b-js .b-fig { opacity: 0; transform: translateY(28px); transition: opacity 1s ease, transform 1.4s ease; }
  .b-js .b-fig.is-in { opacity: 1; transform: none; }
  @keyframes b-sway {
    0%, 100% { transform: rotate(-1.8deg) translateY(0); }
    50% { transform: rotate(1.8deg) translateY(-7px); }
  }

  /* KOVU walking along the bottom of the screen as you read. --p (0 to 1) is set by blog-motion.js. */
  .b-walk { --p: 0; --w: clamp(4.5rem, 9vw, 6.5rem); position: fixed; left: 0; right: 0; bottom: 0; height: calc(var(--w) + .6rem);
            z-index: 40; pointer-events: none; color: #f2ead3; background: #000000; border-top: 1px solid currentColor;
            transition: opacity .6s ease, transform .6s ease; }
  :root[data-site-theme="light"] .b-walk { color: #000000; background: #f2ead3; }
  .b-walk.is-done { opacity: 0; transform: translateY(100%); }
  .b-walk__ahead, .b-walk__trail { position: absolute; left: 0; bottom: .35rem; height: 0; border-bottom: 3px currentColor; }
  .b-walk__ahead { right: 0; border-bottom-style: dashed; opacity: .3; }
  .b-walk__trail { border-bottom-style: solid; border-radius: 3px;
                   width: calc(var(--p) * (100vw - var(--w)) + var(--w) * .55); }
  .b-walk__who { position: absolute; bottom: .2rem; left: 0; width: var(--w);
                 transform: translateX(calc(var(--p) * (100vw - var(--w)))); }
  .b-walk__who > span { display: block; transform-origin: 50% 100%; }
  .b-walk.is-back .b-walk__who > span { transform: scaleX(-1); }
  .b-walk.is-walking .b-walk__who .p-draw { animation: b-step .45s ease-in-out infinite; transform-origin: 50% 100%; }
  @keyframes b-step {
    0%, 100% { transform: translateY(0) rotate(0); }
    50% { transform: translateY(-3px) rotate(-1.5deg); }
  }

  @media (max-width: 800px) {
    .b-drawn { grid-template-columns: minmax(0, 1fr); gap: 0; }
    .b-fig { order: -1; max-width: 13rem; margin: 2rem auto 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    .b-fig .p-draw, .b-walk .p-draw { animation: none !important; }
  }
</style>
"""


def _paragraphs(section: content.BlogSection) -> str:
    return "".join(f'<p class="p-text">{escape(t)}</p>' for t in section.paragraphs)


def _figure(images: scenes._Images, scene: str) -> str:
    art = scenes.drawing(images, *scenes.layers(f"{scene}-scene"), dark_ink=scene in scenes.DARK_INK)
    project = next((p for p in content.PROJECTS if p.scene == scene), None)
    if not art or not project:
        return ""
    return (f'<figure class="b-fig"><a href="projects#{project.id}" data-go-page="projects" '
            f'data-go-section="{project.id}" aria-label="See the project: {escape(project.title)}">{art}</a>'
            f'<figcaption>See the project →</figcaption></figure>')


def render(draft_note: str = "") -> None:
    images = scenes._Images()
    parts = []
    for s in content.BLOG:
        heading = f"<h{s.level}>{escape(s.heading)}</h{s.level}>"
        figure = _figure(images, s.drawing) if s.drawing else ""
        if figure:
            parts.append(f'<section class="b-drawn"><div class="b-text">{heading}{_paragraphs(s)}</div>{figure}</section>')
        else:
            parts.append(f'<section class="b-text">{heading}{_paragraphs(s)}</section>')
    walker = scenes.drawing(images, *scenes.layers("walking-kovu"))
    walk = ('<div class="b-walk" aria-hidden="true"><div class="b-walk__ahead"></div><div class="b-walk__trail"></div>'
            f'<div class="b-walk__who"><span>{walker}</span></div></div>') if walker else ""
    markup = (f'<h1>Blog</h1>{draft_note}<article class="b-post" id="b-post">'
              f'<h2 class="b-title">{escape(content.BLOG_TITLE)}</h2><p class="b-byline">Divya Duraisamy</p>'
              f'{"".join(parts)}{walk}</article>')
    st.html(_CSS.replace("</style>", images.css() + "</style>") + f'<div class="p-wrap">{markup}</div>'
            + fx._script(["custom-features/blog-motion.js"], "BlogMotion.init();"), unsafe_allow_javascript=True)
