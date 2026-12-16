"""Divya Duraisamy's MS Applied Data Science ePortfolio (Streamlit). The words live in portfolio_content.py.

    uv run streamlit run app.py --server.port 8501 --server.headless true
"""

import importlib
from html import escape
from pathlib import Path

import streamlit as st

import blog_page
import heat_model
import next_chapter_examples
import portfolio_content as content
import project_scenes
import site_effects as fx
import walk_planner

# Streamlit reruns this file on every visit but keeps the other files loaded from the first time.
# After a push, that mixes new and old code (the live site broke once until a reboot), so reload
# them each run, each after the ones it uses. The trained model itself stays cached
# (st.cache_resource), so this costs very little.
for module in (heat_model, walk_planner, content, fx, project_scenes, blog_page, next_chapter_examples):
    importlib.reload(module)

st.set_page_config(page_title=content.SITE_TITLE, layout="wide")
HERE = Path(__file__).resolve().parent


# ---- small HTML pieces -------------------------------------------------------------------------

def chip(number: int) -> str:
    o = content.OUTCOME[number]
    circle = "rgba(255,255,255,.55)" if o.ink == "#000000" else "rgba(0,0,0,.3)"
    return f'<span class="p-chip" style="--oc:{o.color};--oi:{o.ink};--ob:{circle}"><b>{o.number}</b>{escape(o.short)}</span>'


def dot(number: int) -> str:
    o = content.OUTCOME[number]
    return f'<span class="p-dot" style="--oc:{o.color};--oi:{o.ink}" title="{escape(o.short)}">{o.number}</span>'


def project_link(project: content.Project, text: str) -> str:
    return (f'<a class="p-more" href="projects#{project.id}" data-go-page="projects" '
            f'data-go-section="{project.id}">{escape(text)}</a>')


def html(markup: str) -> None:
    st.html(f'<div class="p-wrap">{markup}</div>')


def draft_note() -> str:
    return '<p class="p-draft">Draft: text still being reviewed.</p>' if content.DRAFT else ""


# ---- pages -------------------------------------------------------------------------------------

def overview() -> None:
    intro = "".join(f'<p class="p-text">{escape(p)}</p>' for p in content.INTRO)
    html(f'<p class="p-kicker">Master of Applied Data Science · Syracuse University</p>'
         f'<h1>ePortfolio</h1>{draft_note()}{intro}')

    cards = []
    for p in content.PROJECTS:
        tags = "".join(f'<span class="p-tag">{escape(c)}</span>' for c in p.courses)
        chips = "".join(chip(n) for n in sorted(p.outcomes))
        cards.append(
            f'<article class="p-card"><div>{tags}</div><h3>{escape(p.title)}</h3>'
            f'<p class="p-sub">{escape(p.subtitle)}</p><p class="p-text">{escape(p.summary)}</p>'
            f'<div class="p-dots">{chips}</div>{project_link(p, "Read the full project →")}</article>')
    html(f'<h2>The projects</h2><div class="p-cards">{"".join(cards)}</div>')

    blocks = []
    for o in content.OUTCOMES:
        shown = [(p, p.outcomes[o.number]) for p in content.PROJECTS if o.number in p.outcomes]
        items = "".join(f'<li class="p-text">{project_link(p, p.title)}: {escape(s)}</li>' for p, s in shown)
        blocks.append(
            f'<section class="p-outcome" style="--oc:{o.color}"><h3>{dot(o.number)} {escape(o.short)}</h3>'
            f'<p class="p-official">{escape(o.official)}</p><p class="p-text">{escape(o.plain)}</p>'
            f'<p class="p-kicker">How I achieved it</p><ul>{items}</ul></section>')
    html('<h2>What the program teaches, and how I achieved it</h2>'
         '<p class="p-text">The program is built around six learning outcomes. Each has a colour, so you can '
         'spot it on the project cards above and on the Projects page.</p>' + "".join(blocks))
    fx.wave_field()


def projects() -> None:
    toc = "".join(f'<a href="#{p.id}">{escape(p.title)}</a>' for p in content.PROJECTS)
    html(f'<h1>Projects</h1>{draft_note()}<p class="p-text">Each project in full, written for anyone, '
         f'with the program outcomes it shows.</p><nav class="p-toc" aria-label="Projects">{toc}</nav>')
    for number, p in enumerate(content.PROJECTS, start=1):
        project_section(p, number, len(content.PROJECTS))
    fx.wave_field()


# The live tool or charts after each write-up, in a frame of their own: (title, write-up section whose
# text introduces it; that section is left out of the write-up).
TOOLS = {
    "heat": ("Try it: the live forecast", "Try it"),
    "food": ("The charts", ""),
    "recipe": ("Try it: the live app", "Try it"),
    "examples": ("See it in use", ""),
}


def project_section(p: content.Project, number: int, total: int) -> None:
    title, intro_heading = TOOLS.get(p.extra, ("", ""))
    project_scenes.render(p, number, total, skip=(intro_heading,) if intro_heading else ())
    if p.extra:
        with st.container(key=f"tool-{p.id}"):
            intro = next((s for s in p.sections if s.heading == intro_heading), None) if intro_heading else None
            text = "".join(f'<p class="p-text">{escape(t)}</p>' for t in intro.paragraphs) if intro else ""
            html(f'<p class="p-kicker">{escape(p.title)}</p><h3 class="p-tool__title">{escape(title)}</h3>{text}')
            extra(p)
    html('<a class="p-back" href="./" data-go-page="home">← Back to the overview</a>')


def extra(p: content.Project) -> None:
    if p.extra == "heat":
        walk_planner.render()
    elif p.extra == "food":
        charts = HERE / "projects" / "food-insecurity" / "charts"
        shown = [
            ("chart-1.webp", "Food insecurity jumped with the 2008 recession, hit its lowest point in 2021 while "
                             "pandemic relief was in place, then climbed to 13.7% by 2024."),
            ("chart-2.webp", "The South had the highest rate in all 24 years."),
            ("chart-6.webp", "Low income counties average 13.7% food insecurity and high income counties 11.6%."),
            ("chart-5.webp", "Rural counties average about the same food insecurity as metro counties, just more "
                             "spread out."),
        ]
        for start in range(0, len(shown), 2):
            for column, (image, caption) in zip(st.columns(2), shown[start:start + 2]):
                column.image(str(charts / image), caption=caption)
        st.caption("The USDA estimates food insecurity by state, so every county shares its state's rate.")
    elif p.extra == "recipe":
        st.iframe(p.link[1] + "?embed=true", height=760)
    elif p.extra == "examples":
        next_chapter_examples.render()
    if p.link:
        st.link_button(p.link[0], p.link[1])


def blog() -> None:
    if not content.BLOG:
        coming_soon("Blog", content.BLOG_NOTE)()
        return
    blog_page.render(draft_note())
    fx.wave_field()


def video() -> None:
    html(f'<h1>Video</h1><p class="p-text">{escape(content.VIDEO_INTRO)}</p>')
    with st.container(key="video-frame"):
        st.video(str(HERE / content.VIDEO_FILE), alt=content.VIDEO_ALT)
    fx.wave_field()


def coming_soon(title: str, note: str):
    def page() -> None:
        html(f'<h1>{escape(title)}</h1><p class="p-text">{escape(note)}</p>')
        fx.wave_field()
    return page


PAGES = {
    "home": (overview, "Overview", None),
    "projects": (projects, "Projects", "projects"),
    "video": (video, "Video", "video"),
    "blog": (blog, "Blog", "blog"),
}


def make_page(name: str, body):
    def page() -> None:
        fx.site_header(linkedin=content.LINKEDIN, email_code=content.EMAIL_CODE, page=name, pages=st_pages)
        fx.section_links()
        body()

    page.__name__ = f"{name}_page"
    return page


st_pages = {}
for name, (body, title, path) in PAGES.items():
    st_pages[name] = st.Page(make_page(name, body), title=title, url_path=path, default=name == "home")
nav = st.navigation(list(st_pages.values()), position="hidden")

fx.logo_loader()
nav.run()
