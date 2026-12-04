# Project memory

## Product intent & audience

- One-page static personal portfolio for Bolyskhan Yeralim, 3rd-year CS & Software student at KBTU (Almaty); audience includes recruiters, mentors, and robotics/football community.
- Trilingual (Kazakh, Russian, English) with full i18n as a core feature, not an add-on; user personally reviews RU/KK translations — Kazakh must use correct Cyrillic letters (ә, ғ, қ, ң, ө, ұ, ү, һ, і).
- Built as plain static files, no build step; deployable as-is.

## Brand personality & voice

- Personal but professional; neutral, factual tone for academics (no grades/awards claimed in copy).
- FIRST robotics values emphasized: learning, communication, soft skills, inspiring others.

## Visual design & UX direction

- Dark tech theme: near-black background (~#0d1117), light text, single bright accent (electric blue/cyan) for language switcher, links, highlights.
- Rounded cards with subtle borders, generous spacing, clean typography; desktop 2-column section grids, hero photo left/text right; mobile single column, no horizontal scroll 360–1920 px.
- Interactions: burger menu <768 px (full-screen, closes on link click/Esc), smooth scroll, active-section highlight, IntersectionObserver fade/slide-in animations (disabled under prefers-reduced-motion).
- Placeholder images in img/ (portrait, robotics, football) — user will replace with real photos, same filenames.

## Decisions, constraints & rationale

- All visible strings (incl. title, meta description, alt, aria-labels) come from lang/*.json via data-i18n attributes; 108 identical keys per language.
- Language resolution order: ?lang= → localStorage "lang" → browser language → "en"; switching never reloads and preserves scroll; <html lang> updated per switch.
- Missing keys fall back to English with console.warn; failed JSON load keeps current language with a small non-blocking notice.
- Accessibility: semantic HTML, one h1, WCAG AA 4.5:1 contrast, visible focus outlines, keyboard-navigable, aria-expanded on burger, lazy-loaded images (except portrait), translated alt text.
- Privacy constraints (hard rules): no GPA/grades, phone, address, student ID; no contact form — mailto + profile links only; no photos/names of children.
- Extra file beyond original spec: 404.html with its own trilingual handling (js/404-i18n.js).
- Known content: 4 fixed project cards with exact facts/links; subject list grouped by 7 areas with "in progress" badges; contact via eralim06@mail.ru, GitHub Yeralim, LinkedIn.

## Open questions & assumptions

- Real photos pending — placeholders must be replaced, keeping filenames.
- User will self-review RU/KK translations; expect correction feedback.
- GitHub link for project 1 appears truncated ("Software-") in the request — may need verification.
- Accent colour choice (electric blue vs cyan) not finalized.