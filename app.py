"""Divya Duraisamy's MS Applied Data Science ePortfolio (Streamlit). The words live in portfolio_content.py.

    uv run streamlit run app.py --server.port 8501 --server.headless true
"""

import importlib
from html import escape
from pathlib import Path

import streamlit as st

import heat_model
import portfolio_content as content
import site_effects as fx
import walk_planner

# Streamlit reruns this file on every visit but keeps the other files loaded from the first time.
# After a push, that mixes new and old code (the live site broke once until a reboot), so reload
# them each run. heat_model comes before walk_planner, which uses it. The trained model itself stays
# cached (st.cache_resource), so this costs very little.
for module in (heat_model, walk_planner, content, fx):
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
    for p in content.PROJECTS:
        project_section(p)
    fx.wave_field()


def project_section(p: content.Project) -> None:
    tags = "".join(f'<span class="p-tag">{escape(c)}</span>' for c in p.courses)
    credit = f'<p class="p-sub">{escape(p.credit)}</p>' if p.credit else ""
    body = []
    for s in p.sections:
        body.append(f"<h3>{escape(s.heading)}</h3>")
        body += [f'<p class="p-text">{escape(t)}</p>' for t in s.paragraphs]
        if s.bullets:
            body.append('<ul class="p-text">' + "".join(f"<li>{escape(b)}</li>" for b in s.bullets) + "</ul>")
    html(f'<section class="p-section" id="{p.id}"><div>{tags}</div><h2>{escape(p.title)}</h2>'
         f'<p class="p-sub">{escape(p.subtitle)}</p>{credit}{"".join(body)}</section>')

    extra(p)

    how = "".join(f'<li class="p-text">{dot(n)}<span><strong>{escape(content.OUTCOME[n].short)}:</strong> '
                  f'{escape(s)}</span></li>' for n, s in sorted(p.outcomes.items()))
    html(f'<h3>How this project shows the program outcomes</h3><ul class="p-how">{how}</ul>'
         f'<a class="p-back" href="./" data-go-page="home">← Back to the overview</a>')


def extra(p: content.Project) -> None:
    if p.extra == "heat":
        walk_planner.render()
    elif p.extra == "six-sigma":
        charts = HERE / "projects" / "six-sigma" / "charts"
        left, right = st.columns(2)
        left.image(str(charts / "histogram.png"),
                   caption="Before any changes, most walks took 21 to 24 minutes per mile, with a few much slower ones.")
        right.image(str(charts / "scatter.png"),
                    caption="After the changes (red), walks were faster on average but more spread out.")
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
    if p.link:
        st.link_button(p.link[0], p.link[1])


def coming_soon(title: str, note: str):
    def page() -> None:
        html(f'<h1>{escape(title)}</h1><p class="p-text">{escape(note)}</p>')
        fx.wave_field()
    return page


PAGES = {
    "home": (overview, "Overview", None),
    "projects": (projects, "Projects", "projects"),
    "video": (coming_soon("Video", content.VIDEO_NOTE), "Video", "video"),
    "blog": (coming_soon("Blog", content.BLOG_NOTE), "Blog", "blog"),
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
