# MS Applied Data Science ePortfolio

Divya Duraisamy's ePortfolio for Syracuse University's Master of Applied Data Science (IST 782):
Overview, Projects, Video and Blog. It uses the same design as divyaduraisamy.org (logo loader,
header, cream waves, handwriting font, light/dark toggle), with no password page.

## Run it locally

```
uv run streamlit run app.py --server.port 8501 --server.headless true
```

## Where things are

- `portfolio_content.py`: all the words (outcomes, projects, intro, Video and Blog notes). Set
  `DRAFT = False` once the text is reviewed.
- `app.py`: lays out the four pages.
- `overview_scenes.py` + `ui-scrapbook/custom-features/overview-scenes.js`: the Overview's scroll
  scenes, where each project's drawing sends its outcome pieces out to their speech bubbles.
- `assets/overview/`: the drawings for those scenes. `DRAWINGS.md` there lists what's still a
  stand-in; a drawing saved with the listed name replaces its stand-in automatically. The stand-ins
  are redrawn with `uv run --with resvg-py --with pillow python assets/overview/stand-ins/make_stand_ins.py`.
- `site_effects.py` + `ui-scrapbook/`: the design features, copied from the personal site.
- `walk_planner.py`, `heat_model.py`, `data/`: the live Dog Exercise Heat Forecast.
- `projects/six-sigma/make_charts.py`: redraws the Six Sigma charts from `dog_walk_data.xlsx`
  (the spreadsheet stays local; the charts are committed):
  `uv run --with matplotlib --with openpyxl python projects/six-sigma/make_charts.py`
- `projects/food-insecurity/charts/`: charts from the IST 652 notebook.

## Dependencies

Managed with `uv`. Keep `pyproject.toml` and `requirements.txt` in sync (Streamlit Community
Cloud reads `requirements.txt`). Secrets, if any are ever needed, go in `.streamlit/secrets.toml`,
which Git ignores.

## Deploy

Its own GitHub repository and its own Streamlit Community Cloud app (main file `app.py`).
