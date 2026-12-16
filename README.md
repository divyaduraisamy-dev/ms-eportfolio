# MS Applied Data Science ePortfolio

Divya Duraisamy's ePortfolio for Syracuse University's Master of Applied Data Science (IST 782):
Overview, Projects, Video and Blog. It uses the same design as divyaduraisamy.org (logo loader,
header, cream waves, handwriting font, light/dark toggle), with no password page.

## Run it locally

```
uv run streamlit run app.py --server.port 8501 --server.headless true
```

## Where things are

- `portfolio_content.py`: all the words (outcomes, projects, intro, Video page, Blog). `DRAFT = False`
  (final); `True` brings back the "draft" note at the top of the pages.
- `assets/video/portfolio-video.mp4`: the Video page's video ("Final video for website.mp4" from Zoom,
  with its first 1.16 s of silent black cut so it opens on the title slide).
- `app.py`: lays out the four pages.
- `project_scenes.py` + `ui-scrapbook/custom-features/project-scenes.js`: the Projects page's scroll
  scenes. Each project's drawing stays in view while its write-up's heading bubbles fly out of it.
- `assets/scenes/`: the drawings for those scenes. `DRAWINGS.md` there lists what's still a
  stand-in; a drawing saved with the listed name replaces its stand-in automatically. The stand-ins
  are redrawn with `uv run --with resvg-py --with pillow python assets/scenes/stand-ins/make_stand_ins.py`.
- `blog_page.py` + `ui-scrapbook/custom-features/blog-motion.js`: the Blog page. The post itself is
  `BLOG` in `portfolio_content.py`; the walking KOVU along the bottom marks how far you've read, and
  the project drawings sway beside their sections.
- `site_effects.py` + `ui-scrapbook/`: the design features, copied from the personal site.
- `walk_planner.py`, `heat_model.py`, `data/`: the live Dog Exercise Heat Forecast.
- `projects/food-insecurity/charts/`: charts from the IST 652 notebook.
- `next_chapter_examples.py` + `projects/next-chapter/`: "See it in use" under Next Chapter: two real
  conversations with the class app, set ahead of time, saved in `examples.json` by `make_examples.py`
  (it runs the class app with its OpenAI key; the site itself never calls OpenAI). The public version
  of the app is paused in `~/Downloads/next-chapter` (see its STATUS.md).

## Dependencies

Managed with `uv`. Keep `pyproject.toml` and `requirements.txt` in sync (Streamlit Community
Cloud reads `requirements.txt`). Secrets, if any are ever needed, go in `.streamlit/secrets.toml`,
which Git ignores.

## Deploy

Its own GitHub repository and its own Streamlit Community Cloud app (main file `app.py`).
