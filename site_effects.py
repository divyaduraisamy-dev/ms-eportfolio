"""Design features from divyaduraisamy.org, for the ePortfolio's Streamlit pages.

    import site_effects as fx
    fx.logo_loader()      # full-screen logo draw-in (first page load of a session only)
    fx.site_header(...)   # hairline header: logo | Overview · Projects · Video · Blog · Contact | LinkedIn | colour toggle
    fx.wave_field()       # cream wave lines that bend under the cursor, with the required credit
    fx.section_links()    # "Read the full project" links: change page with the logo transition, then scroll

The markup, styles and JavaScript are copies of the personal site's (ui-scrapbook/custom-features).
Scripts run in the page through st.html(..., unsafe_allow_javascript=True) (Streamlit 1.40 or
newer). Only trusted local files are injected.
"""

from __future__ import annotations

import base64
import json
import re
from functools import lru_cache
from pathlib import Path

import streamlit as st

SCRAPBOOK = Path(__file__).resolve().parent / "ui-scrapbook"
CUSTOM = SCRAPBOOK / "custom-features"
NEAT_FONT = CUSTOM / "assets" / "fonts" / "neat-handwriting" / "neat-handwriting.woff2"
GSAP_URL = "https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js"


@lru_cache(maxsize=None)
def _read(relative: str) -> str:
    return (SCRAPBOOK / relative).read_text(encoding="utf-8")


@lru_cache(maxsize=None)
def _component(relative: str) -> str:
    """Component markup without its documentation comment (keeps the page small)."""
    return re.sub(r"<!--.*?-->", "", _read(relative), flags=re.S).strip()


@lru_cache(maxsize=None)
def data_uri(path: Path) -> str:
    types = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
             ".woff2": "font/woff2"}
    mime = types.get(path.suffix.lower(), "image/svg+xml")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def _script(script_files: list[str], start_js: str, needs_gsap: bool = False) -> str:
    """Run feature code in the page.

    Streamlit's HTML cleaner drops any script containing "<" directly followed by a character, so
    the code is sent base64-encoded and decoded in the browser, inside its own function scope,
    after GSAP has loaded when needed. The wrapper below deliberately contains no "<" characters.
    """
    code = "\n".join(_read(f) for f in script_files) + "\n" + start_js
    encoded = base64.b64encode(code.encode("utf-8")).decode("ascii")
    return f"""
<script>
(function () {{
  var source = new TextDecoder().decode(Uint8Array.from(atob("{encoded}"), function (c) {{ return c.charCodeAt(0); }}));
  function run() {{
    try {{ new Function(source)(); }}
    catch (err) {{ console.warn("[site_effects] could not start:", err); }}
  }}
  function loadGsap() {{
    if (window.gsap) return Promise.resolve();
    if (!window.__scrapbookGsap) {{
      window.__scrapbookGsap = new Promise(function (resolve, reject) {{
        var s = document.createElement("script");
        s.src = {json.dumps(GSAP_URL)};
        s.onload = resolve;
        s.onerror = reject;
        document.head.appendChild(s);
      }});
    }}
    return window.__scrapbookGsap;
  }}
  ({"loadGsap()" if needs_gsap else "Promise.resolve()"}).then(run)
    .catch(function (err) {{ console.warn("[site_effects] could not load GSAP:", err); }});
}})();
</script>"""


def _split_svg(markup: str) -> tuple[str, str]:
    """Streamlit strips inline <svg>, so pull it out; JavaScript puts it back after render."""
    match = re.search(r"<svg\b.*?</svg>", markup, flags=re.S)
    if not match:
        return markup, ""
    return markup[: match.start()] + "<div data-svg-slot></div>" + markup[match.end():], match.group(0)


def logo_loader(speed: float = 1.0) -> None:
    """Full-screen black cover where the logo draws itself, then lifts away (once per session)."""
    if st.session_state.get("_site_effects_logo_loader"):
        return
    st.session_state["_site_effects_logo_loader"] = True
    markup, svg = _split_svg(_component("custom-features/logo-loader.html"))
    options = json.dumps({"oncePerSession": True, "speed": speed})
    restore_svg = (
        'var slot = document.querySelector("#c-logo-loader [data-svg-slot]");\n'
        f"if (slot) slot.outerHTML = {json.dumps(svg)};\n"
    )
    start = restore_svg + f'CustomLogoLoader.init("c-logo-loader", {options});'
    st.html(markup + _script(["custom-features/interactions.js"], start), unsafe_allow_javascript=True)


# Page-wide styles: hide Streamlit's own top bar, run the header edge to edge, the handwriting body
# font, the light colour scheme, and the ePortfolio's own pieces (cards, outcome colours, tool frames).
_PAGE_CSS = """
<style>
  [data-testid="stHeader"] { display: none; }
  [data-testid="stMainBlockContainer"] { padding-top: 0 !important; }
  [data-testid="stMain"] { overflow-x: hidden; }
  .stElementContainer:has(> .stHtml > #c-logo-loader),
  .stElementContainer:has(#site-effects-page-css) { margin-bottom: -1rem; }
  .c-site-header { width: 100vw; margin-left: calc(50% - 50vw); }
  .st-key-site-nav { display: none !important; }

  :root .c-site-header { --font-ui: "Rubik", sans-serif; }
  .c-waves__credit, .c-loader__hint { font-family: "Rubik", sans-serif !important; }

  /* Paragraphs in Neat Handwriting (the clearer version of Divya's handwriting), as on divyaduraisamy.org. */
  @font-face { font-family: "Neat Handwriting"; src: url("__NEAT_FONT__") format("woff2"); font-display: swap; }
  [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, .s-text, .p-text, .p-text li {
    font-family: "Neat Handwriting", "Rubik", sans-serif;
    font-size: 1.4rem;
    line-height: 1.35;
  }

  .stApp { transition: none; }
  :root[data-site-theme="light"] .stApp { background-color: #f2ead3; color: #000000; }
  :root[data-site-theme="light"] .stApp h1,
  :root[data-site-theme="light"] .stApp h2,
  :root[data-site-theme="light"] .stApp h3,
  :root[data-site-theme="light"] .stApp [data-testid="stMarkdownContainer"],
  :root[data-site-theme="light"] .stApp [data-testid="stHeadingWithActionElements"] { color: #000000; }
  :root[data-site-theme="light"] .c-waves { --color-bg: #f2ead3; --color-text: #000000; --color-line: #000000; }
  :root[data-site-theme="light"] .p-embed { border-color: #000000; }

  /* ---- ePortfolio pieces ---- */
  .p-wrap { color: inherit; }
  .p-wrap h1, .p-wrap h2, .p-wrap h3 { font-family: "Londrina Solid", sans-serif; font-weight: 400; color: inherit; }
  .p-wrap h1 { font-size: clamp(3rem, 8vw, 5.5rem); line-height: 1; margin: .2rem 0 .3rem; padding: 0; }
  .p-wrap > h2, .p-wrap h2.p-big { font-size: clamp(2.2rem, 5vw, 3.2rem); line-height: 1.05; margin: 2.4rem 0 .4rem; padding: 0; }
  .p-wrap a { color: inherit; }
  .p-kicker { font-family: "Rubik", sans-serif; text-transform: uppercase; letter-spacing: .12em; font-size: .8rem; opacity: .75; margin: 0; }
  .p-draft { font-family: "Rubik", sans-serif; font-size: .85rem; border: 1px dashed currentColor; padding: .45rem .8rem;
             border-radius: 6px; display: inline-block; margin: .6rem 0 0; opacity: .85; }

  /* Outcome colour chips: the same colour wherever an outcome appears. Text colour per outcome (--oi). */
  .p-chip { display: inline-flex; align-items: center; gap: .35em; font-family: "Rubik", sans-serif; font-size: .8rem;
            font-weight: 500; color: var(--oi, #000); background: var(--oc); border-radius: 999px; padding: .2em .7em .2em .25em;
            margin: 0 .35em .4em 0; text-decoration: none; white-space: nowrap; }
  .p-chip b { display: inline-grid; place-items: center; width: 1.45em; height: 1.45em; border-radius: 50%;
              background: var(--ob, rgba(255,255,255,.55)); font-weight: 700; }
  .p-dot { display: inline-grid; place-items: center; width: 1.7em; height: 1.7em; border-radius: 50%; background: var(--oc);
           color: var(--oi, #000); font-family: "Rubik", sans-serif; font-weight: 700; font-size: .8rem; margin-right: .3em; }

  /* Project cards on the Overview */
  .p-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 1.1rem; margin: 1rem 0 0; }
  .p-card { border: 1px solid currentColor; border-radius: 14px; padding: 1.1rem 1.2rem 1rem; display: flex; flex-direction: column; }
  .p-card h3 { font-size: 1.75rem; margin: .1rem 0 .15rem; line-height: 1.05; padding: 0; }
  .p-card .p-sub { font-family: "Rubik", sans-serif; font-size: .9rem; opacity: .8; margin: 0 0 .6rem; }
  .p-card .p-text { font-size: 1.25rem; margin: 0 0 .7rem; flex: 1; }
  .p-card .p-dots { margin: 0 0 .7rem; }
  .p-more { font-family: "Rubik", sans-serif; font-weight: 600; font-size: .95rem; text-decoration: underline;
            text-underline-offset: .2em; cursor: pointer; align-self: flex-start; }
  .p-tag { font-family: "Rubik", sans-serif; font-size: .75rem; border: 1px solid currentColor; border-radius: 999px;
           padding: .1em .6em; margin-right: .35em; white-space: nowrap; display: inline-block; margin-bottom: .3em; }

  /* The six outcomes on the Overview */
  .p-outcome { border-left: 8px solid var(--oc); padding: .2rem 0 .2rem 1rem; margin: 1.4rem 0; }
  .p-outcome h3 { font-size: 1.6rem; margin: 0; padding: 0; }
  .p-outcome .p-official { font-family: "Rubik", sans-serif; font-size: .9rem; opacity: .75; margin: .2rem 0 .4rem; }
  .p-outcome ul { margin: .3rem 0 0; padding-left: 1.2rem; }

  /* Projects page: each project's live tool or charts sit in a frame of their own after its write-up
     (the scenes themselves bring their own styles, project_scenes.py). */
  [class*="st-key-tool-"] { border: 2px solid currentColor; border-radius: 18px; padding: 1.1rem 1.4rem 1.3rem;
                            margin-top: 2.4rem; }
  .p-tool__title { font-size: clamp(1.8rem, 3.5vw, 2.4rem) !important; margin: .1rem 0 .2rem !important; padding: 0 !important; }
  .p-embed { width: 100%; height: 760px; border: 1px solid #f2ead3; border-radius: 12px; background: #fff; }
  /* Video page: the player, framed like the tools, no wider than a comfortable screen. */
  .st-key-video-frame { max-width: 960px; margin-top: .6rem; }
  .st-key-video-frame video { display: block; width: 100%; border: 2px solid currentColor; border-radius: 14px;
                              background: #000; }
  .p-toc { font-family: "Rubik", sans-serif; display: flex; flex-wrap: wrap; gap: .4rem .9rem; margin: .6rem 0 0; font-size: .95rem; }
  .p-back { font-family: "Rubik", sans-serif; font-size: .9rem; margin-top: 1rem; display: inline-block; }
</style>
"""


def site_header(linkedin: str, email_code: str, page: str, pages: dict, transition_logo: str = "solid") -> None:
    """Header row: logo | Overview · Projects · Video · Blog · Contact | LinkedIn | colour toggle.

    `page` is this page's name ("home", "projects", "video", "blog"); `pages` maps those names to the
    st.Page objects. The logo and Overview go home. Call it at the top of every page.
    """
    markup, svg = _split_svg(_component("custom-features/site-header.html"))
    restore_svg = (
        'var slot = document.querySelector("#c-site-header [data-svg-slot]");\n'
        f"if (slot) slot.outerHTML = {json.dumps(svg)};\n"
    )
    addresses = {name: ("./" if name == "home" else name) for name in pages}
    options = json.dumps({"linkedin": linkedin, "email": email_code, "page": page, "pages": addresses,
                          "transition": {"logoStyle": transition_logo}})
    start = restore_svg + f'CustomSiteHeader.init("c-site-header", {options});'
    page_css = (_PAGE_CSS.replace("<style>", '<style id="site-effects-page-css">', 1)
                .replace("__NEAT_FONT__", data_uri(NEAT_FONT)))
    st.html(page_css + markup + _script(["custom-features/interactions.js"], start), unsafe_allow_javascript=True)
    # One hidden in-app link per page (hidden by _PAGE_CSS); the header clicks them.
    with st.container(key="site-nav"):
        for name, target in pages.items():
            with st.container(key=f"site-nav-{name}"):
                st.page_link(target, label=name)


# Links marked data-go-page="projects" data-go-section="<id>" change page the way the header does
# (logo transition), then scroll to that section. Without JavaScript they are ordinary links.
_SECTION_LINKS_JS = """
if (!window.__portfolioSectionLinks) {
  window.__portfolioSectionLinks = true;
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-go-page]");
    if (!a) return;
    var header = document.getElementById("c-site-header");
    var h = header && window.CustomSiteHeader && window.CustomSiteHeader.instances.get(header);
    if (!h) return;
    e.preventDefault();
    window.CustomSiteHeader.goTo(h, a.dataset.goPage, a.dataset.goSection ? { scrollTo: a.dataset.goSection } : {});
  });
}
// Arrived with an address like /projects#food-insecurity: Streamlit draws the page after load, so wait
// for the section, then scroll to it.
if (location.hash.length > 1 && window.__portfolioHashDone !== location.href) {
  window.__portfolioHashDone = location.href;
  var id = decodeURIComponent(location.hash.slice(1)), tries = 0;
  var timer = setInterval(function () {
    var el = document.getElementById(id);
    if (el || ++tries > 40) clearInterval(timer);
    if (el) setTimeout(function () { el.scrollIntoView({ block: "start" }); }, 600);
  }, 200);
}
"""


def section_links() -> None:
    """Install the click handler for [data-go-page] links once per browser tab."""
    st.html(_script([], _SECTION_LINKS_JS), unsafe_allow_javascript=True)


def wave_field(line_color: str = "#f2ead3", height: str = "clamp(220px, 38vh, 440px)") -> None:
    """Black band of cream lines that bend away from the cursor, plus the CC BY-NC credit line."""
    markup = _component("custom-features/wave-field.html")
    markup = markup.replace("--color-line: #f2ead3;", f"--color-line: {line_color};", 1)
    markup = markup.replace("--layout-wave-height: clamp(260px, 45vh, 520px);", f"--layout-wave-height: {height};", 1)
    start = 'WodWaves.init("c-wave-field"); WodWaves.enableCursor("c-wave-field");'
    st.html(markup + _script(["wodniack-dev/interactions.js"], start, needs_gsap=True), unsafe_allow_javascript=True)
