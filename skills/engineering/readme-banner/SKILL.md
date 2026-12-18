---
name: readme-banner
description: Design a repository README banner as one self-contained SVG with an outlined wordmark. Use for a repository hero image, logo strip or README header redesign.
---

# README Banner

Follow the project's README, asset paths, licensing practices and hosting constraints. Use `assets/banner.svg` and `README.md` as examples. With only supplied material or read-only access, return SVG source and placement instructions. A finished banner needs licensed outlines and a visual check.

First drafts of README banners tend to land on the same thing: a dark card with monospace text and feature chips. It says "developer tool" and nobody remembers it. The banners that work turn the project's *name* into a picture. Most of this skill is about getting there on the first try.

## Workflow

### 1. Collect real facts

Read the README, repo description, and main entry points. Note what the project literally does, its commands or surfaces, and any **real** numbers: counts from a run, file totals, supported platforms. Banner annotations use only these. A made-up "10x faster" erodes trust in an open-source repo, while a real measured number reads as confident.

### 2. Concept from the project's identity, not its feature list (the step that matters)

Ask what the project's name means or evokes, what it does, or what world its names come from, then draw that. The product idea should live inside the picture instead of being listed beside it.

Write three distinct concepts in one line each and pick the strongest. Reject any concept that comes down to "dark card + monospace + feature chips" or "gradient + logo + tagline". Those are the defaults every repo already has. If a concept could swap in another project's name without changing anything, it is not a concept yet.

### 3. Palette and type

- **Background:** paint your own, never transparent, so one file reads on light and dark themes; a transparent banner loses its dark text on dark mode or its light text on light mode. Dark is the easy default, and a light design works too if it sits on its own edged card. Swapping files per theme with `<picture>` is possible but doubles the maintenance.
- **Colors:** three to five, derived from the concept rather than a stock gradient.
- **Wordmark face:** any font whose license allows embedding it as outlines. SIL OFL 1.1 fonts are the simplest case, and Google Fonts hosts many; download the font file and its license together:
  ```bash
  curl -sSfLO https://raw.githubusercontent.com/google/fonts/main/ofl/<family>/<File>.ttf
  curl -sSfLO https://raw.githubusercontent.com/google/fonts/main/ofl/<family>/OFL.txt
  ```
  Prefer a suitable local font with its license. Download only when authorized. Check the license before outlining a system or commercial font. Outlining a short wordmark is common practice, but a public repo is better off not leaving the question open.
- **Secondary text** (eyebrow, tagline, labels) can stay as `<text>` with a system stack like `'Helvetica Neue', Helvetica, 'Segoe UI', sans-serif`. Small text falls back gracefully; a wordmark does not.

### 4. Wordmark to outlines

Reuse an approved outlined wordmark, an available vector editor's text-to-path operation or the bundled `scripts/wordmark.py`. For the helper, locate this skill's folder and use an available Python 3.10+ with fontTools. If the environment uses uv and dependency installation is authorized, `uv run` can also run the script. If none of these options is available, provide a concept proof and flag outline conversion as pending.

```bash
python3 "<skill-dir>/scripts/wordmark.py" "<Font>.ttf" "<NAME>" \
  --width 760 --x 92 --baseline 200 --fill "#EDE6DA"
```

This prints one `<g transform="translate(..) scale(..)"><path/></g>` to paste in. Metrics go to stderr; use `top y` to place eyebrow lines above the mark. The scale is derived from `--width`, so changing fonts never needs hand-tuned numbers. `--tracking` adds letter spacing in font units, and `--fill` takes a color or a gradient reference.

Outlines preserve the wordmark's spacing in viewers without the original font. A text fallback can change the width or clip the name.

### 5. Compose the SVG

Use a wide canvas; `viewBox="0 0 1600 520"` (about 3:1) suits most READMEs. Guidelines, each with the reason it exists:

- `role="img"`, an `aria-label`, `<title>`, and a `<desc>` that states the concept, for screen readers.
- A comment naming the font and its license file, so the license travels with the art.
- No external references (`@import`, linked fonts, images or `href`s to other files or URLs). Keep the image usable offline.
- Prefer plain geometry (`rect`, `line`, `path`, `circle`, `pattern`, `clipPath`, `mask`, gradients). Filters and embedded raster images do render, but filters vary between renderers and raster bloats the file and its diffs, so check them in the target viewer if you use them.
- Reuse one wordmark path under two `clipPath`s for split or cut effects instead of drawing it twice.
- Keep it small and diffable.
- Size every container from the text it holds (a card or capsule from its label, a plate from its longest row), never by eye. Fixed sizes are where overflows come from.
- For repeated elements (one card or slot per item), generate the SVG with a script rather than writing it by hand. Whether to commit the script is the repo's call; committing it makes later edits reproducible.

### 6. Render and inspect

Use a browser, SVG viewer or project renderer at full and phone widths. If rendering is unavailable, report visual validation as pending. For example, with `rsvg-convert` and a private scratch directory set in `TMPDIR`, run

```bash
rsvg-convert -w 1600 assets/banner.svg -o "$TMPDIR/banner.png"
rsvg-convert -w 420  assets/banner.svg -o "$TMPDIR/banner-phone.png"
```

Inspect both sizes.
- Does the wordmark sit inside the canvas, with nothing overflowing or clipped by accident?
- Does the concept read at phone width?
- Would a stranger remember it?

Fix and re-render until the answers are yes. Report which viewer you checked.

**Theme from the project's own culture.** If the project's names come from somewhere, ask whether the banner should carry it. If it should, make the theme visible through the palette and original motifs. Avoid logos, title text and copied art, which belong to their owners.

**When the user is unsure, show variants side by side.** Put them on one comparison page (each SVG as a base64 `<img>` so ids can't collide) with the current favorite on top for reference. Make the variants genuinely different: different concept, typeface and palette, as if from different designers. Use private scratch space for variant previews and keep user-selected deliverables.

### 7. Wire it in

Use the README's existing format and relative paths. For Markdown, a standard image link works when the host strips HTML. If the host accepts HTML, a centered example is
```html
<p align="center">
  <img src="assets/banner.svg" alt="<Name>: <one-line description>" width="100%">
</p>
```
Keep the SVG, license and README together. Report their actual locations. Commit or push only when authorized.

## Done when

- The banner renders cleanly at full and phone width in the target viewer or a named local preview.
- Only real facts appear on it, and the wordmark is outlines, not `<text>`.
- The license file sits beside it, and the README shows it at the top.
