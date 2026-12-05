# AGENTS.md — instructions for AI coding agents

This file tells any AI coding agent (Bolt.new, Claude, Copilot, Cursor, etc.) how to work on this repository. Read it fully before changing anything.

## Project scope
Static, one-page, trilingual (Kazakh / Russian / English) personal website of Bolyskhan Yeralim, 3rd-year Computer Science and Software student at KBTU. Hosted on InfinityFree free static hosting.

**In scope:** Home, Education, Subjects, Robotics & Mentoring, Football & Activities, Projects, Future Plans, Contact & Privacy, 404 page.
**Out of scope:** authentication, databases, contact forms, analytics, cookies, frameworks, build tools.

## Hard rules
1. Plain HTML5, CSS3 and vanilla JavaScript only. Never add React, Vite, Tailwind build, npm packages or a `package.json`.
2. Never hard-code visible text in HTML or JS. Every string goes into `lang/en.json`, `lang/ru.json` and `lang/kk.json` with the **same key** in all three files.
3. Never invent facts about the author (awards, numbers, projects, skills). If content is missing, add a `TODO:` placeholder and report it.
4. Never publish GPA, grades, phone numbers, home address, student ID, children's names, or photos where a child can be recognised (blur faces and printed names).
5. Never commit secrets, passwords or API keys.
6. No inline styles and no inline scripts.
7. No third-party scripts from CDNs; icons are inline SVG. The only external resource is the Inter font from Google Fonts.

## Commands
```bash
# Run locally (fetch() needs a server)
python3 -m http.server 8000      # open http://localhost:8000

# Check that all language files have identical keys
python3 -c "import json;k=[set(json.load(open(f'lang/{l}.json',encoding='utf-8'))) for l in ('en','ru','kk')];print('OK' if k[0]==k[1]==k[2] else ('missing', k[0]^k[1], k[0]^k[2]))"
```
Deployment: upload everything except `.git/` and `docs/` to `htdocs/` on InfinityFree via File Manager or FTP.

## Repository map
| Path | Purpose |
| --- | --- |
| `index.html` | One page; elements carry `data-i18n`, `data-i18n-alt`, `data-i18n-aria` keys |
| `404.html` | Error page, links back to Home |
| `css/style.css` | Dark theme; colours and spacing as CSS variables in `:root`; mobile-first |
| `js/i18n.js` | Language detection (URL → localStorage → browser → en), JSON loading, fallback to English |
| `js/main.js` | Burger menu, smooth scroll, active-section highlight, IntersectionObserver animations, renders subject and project cards from keys |
| `js/404-i18n.js` | Self-contained translations for the 404 page |
| `.htaccess` | ErrorDocument 404, UTF-8, HTTPS redirect |
| `lang/*.json` | All visible text, flat keys like `nav.home`, `about.kbtu` |
| `img/` | WebP images under 300 KB |
| `docs/` | Mermaid UML sources |

## Conventions
- Key names: `section.item` in lowercase (e.g. `robotics.title`, `contact.privacy`).
- CSS: BEM-like class names (`card`, `card__title`, `nav--open`); colours only through variables.
- JS: ES6 modules or IIFEs, `const`/`let`, no globals except one namespace if needed; comment non-obvious logic.
- Commits: small and meaningful, imperative mood (`Add Kazakh translations for robotics section`).
- Accessibility: one `h1`, logical heading order, visible focus, contrast ≥ 4.5:1, `alt` on every image, `aria-expanded` on the burger.
- Animations must respect `prefers-reduced-motion`.

## Acceptance criteria (must stay true after every change)
- **AC-01** Home shows name, "3rd-year CS and Software student at KBTU" and navigation above the fold.
- **AC-02** Choosing KK / RU / EN on any section changes all text (nav, buttons, `<title>`, alt, meta description) without reload and keeps the scroll position.
- **AC-03** After reload the last chosen language is restored.
- **AC-04** Education shows KBTU, major, RPhMS with honours — no GPA or grades.
- **AC-05** Robotics shows FTC 2023 and the mentoring role; children appear only with blurred faces and without names.
- **AC-06** At 360 px the burger menu lists all sections; no horizontal overflow from 360 to 1920 px.
- **AC-07** Contact has only email and profile links; no phone or address.
- **AC-08** Tab reaches every interactive element with visible focus; all images have alt text.
- **AC-09** Projects shows at least 3 projects, each with description, stack and a working link.

## Cache busting
After changing CSS, JS or lang files, bump the version in three places: `?v=` in `index.html` and `404.html`, and `ASSET_VERSION` in `js/i18n.js`. Otherwise visitors may see old files from the browser cache.

## Before you finish a task
1. Run the key-check command above.
2. Open the page at 360 px and 1366 px widths.
3. Switch through all three languages and look for untranslated or English text in KK/RU.
4. List changed files and any TODOs you left.
