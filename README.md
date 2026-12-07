# alexjerpelea.com

A small static personal site: black monospace text on white, with one 1-bit
dithered picture at the top of the home page.

## Run

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # production bundle in dist/
```

Pushing to `main` deploys `dist/` to GitHub Pages.

## Structure

| File                         | Role                                                    |
| ---------------------------- | ------------------------------------------------------- |
| `index.html`                 | Home: banner, name, description, links, research titles |
| `research.html`              | All research                                            |
| `projects.html`              | Other projects                                          |
| `awards.html`                | Awards                                                  |
| `writing.html`               | Writing (coming soon)                                   |
| `src/style.css`              | The one stylesheet every page shares                    |
| `src/banner.png`             | The home page picture                                   |
| `tools/banner.py`            | Regenerates the picture, or dithers a photo into it     |
| `public/*.html`, `public/img`| The research write-ups, served as they are              |

Text still to be written is marked with a `<!-- FILLER -->` comment in the HTML.

## Changing the picture

```bash
python tools/banner.py              # the procedural placeholder landscape
python tools/banner.py photo.jpg    # your own photo, dithered the same way
```

Needs `numpy` and `pillow`. To change the ink colour, change `INK` in
`tools/banner.py` and `--blue` in `src/style.css` together.

A new top-level page also has to be added to `input` in `vite.config.js`.
