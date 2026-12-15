# Drawings for the Projects page scenes

Save each drawing in `ms-eportfolio/assets/scenes/`, named exactly as listed. The page picks a file up
on its next run, so there's nothing else to change. Until a file of yours is there, the page uses the
stand-in of the same name from `stand-ins/` (drawn in your marker-and-scribble style by
`stand-ins/make_stand_ins.py`).

**How each drawing is built**

- **Scene drawings** have two layers, like the Recipe Finder art: `name-ink.webp` (the black lines, which
  turn cream on the dark page) and, if it has colour, `name-color.webp` (used as it is). Transparent
  background, about 1000 px wide.
- **Outcome pieces** (the small drawings under each project's drawing, one per outcome it shows) have `name-ink.webp` for the lines
  and `name-fill.webp` for the part to colour, scribbled or filled in **black**. The page paints that
  part in the outcome's exact colour, so you don't have to match the hex codes. (A `name-color.webp`
  instead of `-fill` is used as it is.) About 300 × 300 px, transparent background.
- PNG and SVG work too.

**Outcome colours** (for reference; the page applies them):
1 collecting data #8DA28C · 2 insight to action #728C00 · 3 charts and models #7C5C6F ·
4 programming #FFAD7B · 5 communicating #2f4b5b · 6 ethics #A4530C

## 1. Scenes

Two of the four scenes use your drawings from divyaduraisamy.org (copied here, resized). Your bowl-and-can drawing (`recipe-scene`) is no longer used: you asked for it to come off the Recipe Finder.
To replace one, save a new drawing with the same name.

| Done | File name | What it is |
|---|---|---|
| ☑ | `dog-scene` | Your walk button: you walking KOVU over "What time should we go on a walk?" (ink only) |
| ☑ | `food-scene` | Your tables of grocery bags (ink + colour) |
| ☐ | `chopped-scene` | Recipe Finder, beside its section of the Blog (not on the Projects page). **Stand-in for now:** fruits and vegetables chopped on a cutting board, with the knife (ink + colour). Spaghetti would work too |
| ☐ | `books-scene` | Next Chapter. **Stand-in for now:** a stack of books and a reading lamp |
| ☑ | `bubble` | The frame around each heading bubble ("The problem", "What I did"): the hand-drawn box from your password page (ink only) |
| ☑ | `walking-kovu` | The Blog page's reading line: you walking KOVU, cut from your walk button drawing (ink only) |

## 2. Outcome pieces

One piece per outcome, shown under every project's drawing. All six are stand-ins for now.

| Done | File name | What to draw |
|---|---|---|
| ☐ | `piece-1-data` | A clipboard with a checklist |
| ☐ | `piece-2-action` | A lit light bulb |
| ☐ | `piece-3-model` | A bar chart with a trend line |
| ☐ | `piece-4-code` | An open laptop with `</>` on the screen |
| ☐ | `piece-5-communicate` | A speech bubble with three dots |
| ☐ | `piece-6-ethics` | A balance scale |

**Optional, per project:** a piece named for its scene is used in that scene only, instead of the shared
one. For example `dog-3-model` (a thermometer) replaces the bar chart for the dog project alone. The scene
names are `dog`, `food`, `books` and `recipe`; the outcome endings are `1-data`, `2-action`, `3-model`,
`4-code`, `5-communicate` and `6-ethics`. Some ideas:

| Scene | Ideas |
|---|---|
| dog | `dog-1-data` a cloud with a sun · `dog-2-action` a leash · `dog-3-model` a thermometer · `dog-5-communicate` a paw print in a speech bubble · `dog-6-ethics` a water bowl |
| food | `food-2-action` a hand holding out an apple · `food-4-code` a notebook page · `food-5-communicate` a megaphone |
| books | `books-1-data` a card-catalog drawer · `books-3-model` a magnifying glass over a book · `books-6-ethics` a shield |
| recipe | `recipe-1-data` a jar on a shelf · `recipe-2-action` a pot with steam · `recipe-5-communicate` a recipe card · `recipe-6-ethics` a heart with a spoon |
