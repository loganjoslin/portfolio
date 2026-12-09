# Logan Joslin – engineering portfolio

A static website built with [Eleventy](https://www.11ty.dev/). Pages are written as
templates in `src/`, and the build turns them into plain HTML, CSS and a small script
in `_site/`. Nothing runs on a server, so it can be hosted anywhere that serves files.

`_site/` in this folder is already built. To look at it right away, open
`_site/index.html` in a browser. Some fonts and preview features only work through a
local server, so use the preview steps below before judging the details.

## Preview on your computer

1. Install [Node.js](https://nodejs.org/) (the LTS version) once.
2. In this folder, run `npm install` once. It downloads the build tools into `node_modules/`.
3. Run `npm start` (or double-click `preview.cmd` on Windows) and open
   <http://localhost:8080>. Saving any file in `src/` rebuilds the page you're looking at.

`npm run build` rebuilds `_site/` without starting the preview server.

If Node isn't installed, `preview.cmd` falls back to serving the already-built `_site/`
with Python, if you have it.

## Where things are

| Path | What it holds |
|---|---|
| `src/_data/site.js` | Name, email, LinkedIn, GitHub, availability line, "updated" date |
| `src/index.njk` | Home page. The project list (text, links, thumbnails) is the `featured` list at the top of the file |
| `src/about.njk` | About page: bio, experience, education, awards, tools |
| `src/work/*.njk` | One file per project page |
| `src/_includes/layouts/` | `paper.njk` frames the home and about pages; `base.njk` and `project.njk` frame the project pages |
| `src/_includes/macros.njk` | Figure, video, animation player, decision and chart building blocks |
| `src/_includes/charts/` | Charts and diagrams as SVG |
| `src/_data/evidence.js` | The evidence labels shown under figures |
| `src/_data/cam.json` | Cam profile and spring data for the interactive cam figure |
| `src/assets/` | Stylesheets (`paper.css` for home and about, `site.css` for project pages), scripts, fonts, KaTeX styles, link-preview image |
| `src/media/` | Original images and videos, one folder per project |
| `tools/charts/make_charts.py` | Regenerates the charts and `cam.json` from the source numbers |

## Common edits

**Change contact details or the availability line.** Edit `src/_data/site.js`.

**Add the résumé.** Save the PDF as `src/media/files/Logan_Joslin_Resume.pdf` and rebuild.
The "Résumé (PDF)" links in the header, hero and contact section appear automatically
once the file exists.

**Edit a project's text.** Open its file in `src/work/`. The block at the top, between
the `---` lines, holds the title, summary, title-block fields (`meta`), the "On this page"
list (`toc`) and the home-page card (`card`). The sections below it are HTML. Each
section's `id` must match an entry in `toc`.

**Replace or add an image.** Put the original (JPG or PNG, up to about 2400 px wide) in
the project's folder in `src/media/`, then reference it with the figure macro:

```njk
{{ m.fig("/media/rover/new-photo.jpg", "Alt text: what the image shows", "Caption.", "photo") }}
```

The fourth argument is the evidence label: `built`, `machined`, `measured`, `photo`,
`video`, `team` (filled square: real hardware or data), `calc`, `model`, `fea`, `cad`,
`drawing`, `sim`, `software` (outline: analysis or design) or `planned` (dashed: not done
yet). Combine labels with a comma, e.g. `"cad,calc"`. Add `size="wide"` for a
full-width figure or `size="narrow"` for a small portrait photo.

The build converts every image to WebP at 480, 960, 1600 and 2400 px and lets the
browser pick the right size, so originals don't need to be resized by hand.

**Add a project.** Copy an existing file in `src/work/`, change `permalink`, `order`
(position on the home page; the first two are shown as large rows), `title`,
`shortTitle`, `context`, `summary`, `meta`, `toc` and `card`, then rewrite the blocks.
Set `math: true` in the front matter if the page uses equations. To hide a page while
you work on it, add `draft: true`.

**Equations.** Inline: `{% m "V_\\text{set}" %}` (double the backslashes inside the
quotes). Display: `{% eq %}K = \frac{az + \tfrac12 bz^2}{M}{% endeq %}` (single
backslashes). They are rendered with KaTeX during the build, so no math script loads
in the browser.

**Charts.** The charts are SVG files generated from the numbers in
`tools/charts/make_charts.py`. Change the numbers there and run
`python3 tools/charts/make_charts.py` (needs Python 3). Hover and keyboard tooltips come
from the `data-tip` attributes the script writes.

## Look of the site (theme)

The site has two looks. `theme` in `src/_data/site.js` picks one:

- `theme: "editorial"` (current): grey-green paper, forest-green accents, Source Serif 4 headings over Source Sans 3 text. All of it lives in `src/assets/css/theme-editorial.css`, which loads after `paper.css` and only overrides it.
- `theme: ""`: the original warm paper look in `paper.css` alone.

Switching is that one line; nothing else changes. Copies of the files as they were before the editorial theme are in `backups/before-editorial-theme/`.

## Videos

Videos are H.264 MP4 without audio, with `faststart` so they begin playing before they
finish downloading. Keep each under about 4 MB. Examples with [ffmpeg](https://ffmpeg.org/):

```sh
# CAD animation for the scrubbing player: a keyframe every 30 frames keeps scrubbing smooth
ffmpeg -i input.mp4 -an -vf "scale=1600:-2" -c:v libx264 -preset slower -crf 27 \
  -tune animation -g 30 -pix_fmt yuv420p -movflags +faststart a4-exploded.mp4

# Phone clip: trim, scale to 540 px wide, drop audio
ffmpeg -ss 6 -to 40.5 -i clip.MOV -an -vf "scale=540:-2" -c:v libx264 -preset slower \
  -crf 26 -pix_fmt yuv420p -movflags +faststart arm-on-course.mp4

# Poster frame shown before the video loads
ffmpeg -ss 18 -i arm-on-course.mp4 -frames:v 1 -c:v libwebp -quality 82 arm-on-course.webp
```

Use `m.clip(...)` for real footage (normal video controls) and `m.player(...)` for CAD
animations (chapters and a scrubber). Both only download the video when someone
presses play.

## Publishing

The site is set up to live at **https://loganjoslin.com** (domain registered with
Cloudflare), hosted free on GitHub Pages.

- `.github/workflows/deploy.yml` builds the site and publishes it on every push to `main`.
  One-time setup in the repository: Settings → Pages → Source: "GitHub Actions", then
  Custom domain: `loganjoslin.com` and, once the certificate is issued, "Enforce HTTPS".
- DNS at Cloudflare (DNS → Records), all "DNS only" (grey cloud):
  four `A` records for `loganjoslin.com` → `185.199.108.153`, `185.199.109.153`,
  `185.199.110.153`, `185.199.111.153`, and a `CNAME` for `www` → `loganjoslin.github.io`.
- `.gitignore` keeps `backups/` and media that no page uses out of the repository.
- `url` in `src/_data/site.js` is the address used for link previews and canonical links.

This does not touch the existing `Project-Portfolio` repository or its site.

## Before each update goes live

- Open every page at phone width and check that nothing runs off the screen.
- Check that new photos don't show private information: screens, addresses,
  other people's messages, IP addresses or credentials.
- Keep the evidence labels honest: a CAD render is `cad`, not `built`.
- Update `updated` in `src/_data/site.js`.

## Credits

Typeface: [Archivo](https://github.com/Omnibus-Type/Archivo) by Omnibus-Type, SIL Open
Font License (`src/assets/fonts/ARCHIVO-OFL.txt`). Equations: [KaTeX](https://katex.org/),
MIT licence. All project images, videos, drawings and data are Logan Joslin's unless a
caption says otherwise.
