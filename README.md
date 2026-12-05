# Bolyskhan Yeralim — Personal Website

Trilingual (Kazakh, Russian, English) personal website built for **Software Engineering — TSIS #01** at KBTU, using a documented vibe-coding workflow.

- **Live site:** https://TODO.freedev.app (fill in after deploy) (HTTPS)
- **Author:** Bolyskhan Yeralim, 3rd-year Computer Science and Software, KBTU
- **Vibe-coding platform:** Bolt.new (free tier), plus Claude for planning and review
- **Hosting:** InfinityFree (free subdomain)

## Features
- One-page site: Home, Education, Subjects, Robotics & Mentoring, Football & Activities, Projects, Plans, Contact
- Language switcher (KK / RU / EN) on every section, no page reload, choice saved in `localStorage`
- Responsive layout (360–1920 px), dark theme, scroll animations (disabled with `prefers-reduced-motion`)
- Accessible: semantic HTML, alt text, keyboard navigation, WCAG AA contrast
- No GPA, grades, phone, address or children's photos are published (privacy by design)

## Tech stack
Plain HTML5, CSS3 and vanilla JavaScript. No build step, no npm dependencies.

## Project structure
```
index.html        one page; texts referenced by data-i18n keys
404.html          error page
css/style.css     styles (dark theme, mobile-first)
js/i18n.js        language detection, JSON loading, translation
js/main.js        burger menu, smooth scroll, animations, subject/project cards
js/404-i18n.js    small translation script for the 404 page
.htaccess         404 page, UTF-8, HTTPS redirect for Apache/InfinityFree
lang/{kk,ru,en}.json   all site texts (105 identical keys)
img/              optimized WebP images
docs/             Mermaid UML sources (sequence and class diagrams)
tests/            automated acceptance tests (Playwright)
favicon.svg       site icon
AGENTS.md         instructions for AI coding agents
```

## Run locally
The site loads JSON with `fetch`, so open it through a local server, not by double-clicking:
```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Tests
Automated acceptance tests (Playwright, 19 checks mapped to AC/FR/NFR IDs):
```bash
pip install playwright && playwright install chromium
python3 -m http.server 8000 &
mkdir -p tests/out && python3 tests/run_tests.py http://localhost:8000 tests/out
```
Also checked: W3C Nu HTML Checker (0 errors), Lighthouse 100/100/100/100 (mobile and desktop).

## Deploy (InfinityFree)
1. Log in to InfinityFree, open the account's File Manager (or connect via FTP).
2. Upload all files into `htdocs/`, including the hidden `.htaccess` (keep the folder structure; do not upload `docs/` or `.git/`).
3. Enable the free SSL certificate for the subdomain, then uncomment the HTTPS redirect in `.htaccess` and open the `https://` URL.
4. Check every language, section, image and the mobile layout on the live URL.

## How to add or edit text
Edit the same key in all three files in `lang/`. Keys must stay identical across `kk.json`, `ru.json` and `en.json`.

## Credits and licences
| Item | Licence |
| --- | --- |
| Inter font via Google Fonts | SIL Open Font License 1.1 |
| Lucide icons (mail, github, linkedin), inlined as SVG | ISC |
| Photos | Own photos of the author; people shown gave permission |
| Initial code | Generated with Bolt.new (first commit), then reviewed and fixed with Claude by the author (later commits) |

## Release
- Tag: `v1.0`
- Final commit: TODO
- Launch date: TODO

## License
Code: MIT (see `LICENSE`). Personal texts and photos: all rights reserved.
