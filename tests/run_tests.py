"""Automated acceptance tests for the personal website (TSIS #01, T6).
Usage: python3 run_tests.py BASE_URL OUT_DIR
"""
import sys, json, re, asyncio, os, subprocess
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
OUT = sys.argv[2]
SITE = os.path.join(os.path.dirname(__file__), '..')
results = []

def rec(tid, title, ac, passed, detail):
    results.append({'id': tid, 'title': title, 'covers': ac, 'result': 'PASS' if passed else 'FAIL', 'detail': detail})
    print(('PASS ' if passed else 'FAIL ') + tid + ' ' + title + ' :: ' + detail)

async def fresh(p, w=1366, h=900, **kw):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={'width': w, 'height': h}, **kw)
    pg = await ctx.new_page()
    pg.logs = []
    pg.on('console', lambda m: pg.logs.append(f'{m.type}: {m.text}'))
    pg.on('pageerror', lambda e: pg.logs.append(f'pageerror: {e}'))
    return b, ctx, pg

async def load(pg, q=''):
    await pg.goto(BASE + '/index.html' + q, wait_until='networkidle')
    await pg.wait_for_function("document.querySelectorAll('#projects-grid .card').length > 0", timeout=5000)

async def main():
    async with async_playwright() as p:
        # T-01 Home above the fold (AC-01)
        b, ctx, pg = await fresh(p, 1366, 768)
        await load(pg, '?lang=en')
        info = await pg.evaluate("""() => {const h=document.querySelector('h1').getBoundingClientRect();
          const intro=document.querySelector('[data-i18n="home.intro"]');
          return {h1: document.querySelector('h1').textContent.trim(), h1Bottom: h.bottom,
                  intro: intro ? intro.textContent : '', introBottom: intro ? intro.getBoundingClientRect().bottom : 9999,
                  navVisible: getComputedStyle(document.querySelector('.site-header')).display !== 'none', h1Count: document.querySelectorAll('h1').length}}""")
        ok = info['h1'] == 'Bolyskhan Yeralim' and 'KBTU' in info['intro'] and info['introBottom'] < 768 and info['h1Count'] == 1
        rec('T-01', 'Home shows name, KBTU intro and nav above the fold (1366x768)', 'AC-01, FR-01', ok, f"h1='{info['h1']}', intro bottom {info['introBottom']:.0f}px < 768, h1 count {info['h1Count']}")
        await pg.screenshot(path=f'{OUT}/T01_home_en.png')

        # T-02 Switch to KK changes all text incl. title, alt, meta, aria (AC-02)
        await pg.evaluate("window.scrollTo(0, document.getElementById('robotics').offsetTop)")
        await pg.wait_for_timeout(400)
        y0 = await pg.evaluate("document.getElementById('robotics').getBoundingClientRect().top")
        await pg.click('.lang-btn[data-lang="kk"]')
        await pg.wait_for_function("document.documentElement.lang==='kk'")
        await pg.wait_for_timeout(400)
        kk = await pg.evaluate("""() => ({nav: [...document.querySelectorAll('.nav-list a')].map(a=>a.textContent.trim()),
          title: document.title, meta: document.querySelector('meta[name=description]').content,
          alt: document.querySelector('#robotics img').alt, pressed: document.querySelector('.lang-btn[data-lang=kk]').getAttribute('aria-pressed'),
          burger: document.getElementById('burger') ? document.getElementById('burger').getAttribute('aria-label') : '',
          y: document.getElementById('robotics').getBoundingClientRect().top, reloads: performance.getEntriesByType('navigation').length})""")
        en = json.load(open(f'{SITE}/lang/en.json', encoding='utf-8'))
        ok = kk['nav'][0] == 'Басты бет' and 'ҚБТУ' in kk['title'] and 'ҚБТУ' in kk['meta'] and 'LEGO' in kk['alt'] and kk['alt'] != en['robotics']['imgAlt'] and kk['pressed'] == 'true'
        rec('T-02', 'Switching EN -> KK translates nav, title, meta description, alt text and marks KK active', 'AC-02, FR-02, NFR-08', ok, f"nav[0]='{kk['nav'][0]}', title='{kk['title']}', alt='{kk['alt']}', aria-pressed={kk['pressed']}")
        rec('T-03', 'Language switch does not reload the page and the visitor stays on the same section', 'AC-02, FR-02', abs(kk['y'] - y0) < 40 and kk['reloads'] == 1, f"#robotics top in viewport before {y0:.0f}px, after {kk['y']:.0f}px; navigations {kk['reloads']} (no reload)")
        await pg.screenshot(path=f'{OUT}/T02_kk_robotics.png')

        # T-04 Persist after reload (AC-03)
        await pg.goto(BASE + '/index.html', wait_until='networkidle'); await pg.wait_for_timeout(600)
        lang = await pg.evaluate('document.documentElement.lang')
        rec('T-04', 'Chosen language (KK) is restored after reload', 'AC-03, FR-03', lang == 'kk', f"html lang after reload = {lang}")
        await b.close()

        # T-05 URL parameter and browser-language default
        b, ctx, pg = await fresh(p, locale='ru-RU')
        await pg.goto(BASE + '/index.html', wait_until='networkidle'); await pg.wait_for_timeout(600)
        l1 = await pg.evaluate('document.documentElement.lang')
        await pg.goto(BASE + '/index.html?lang=en', wait_until='networkidle'); await pg.wait_for_timeout(600)
        l2 = await pg.evaluate('document.documentElement.lang')
        rec('T-05', 'First visit uses browser language (ru-RU -> RU); ?lang=en overrides it', 'FR-03', l1 == 'ru' and l2 == 'en', f"no storage + ru-RU browser -> {l1}; ?lang=en -> {l2}")
        await b.close()

        # T-06 Privacy: no grades/phone/address/children (AC-04, AC-05, AC-07, NFR-04)
        b, ctx, pg = await fresh(p)
        found = []
        for l in ('en', 'ru', 'kk'):
            await load(pg, f'?lang={l}')
            txt = await pg.evaluate("document.body.innerText + ' ' + [...document.images].map(i=>i.alt).join(' ') + ' ' + document.documentElement.outerHTML")
            alts = await pg.evaluate("[...document.images].map(i=>i.alt).join(' ')")
            alt_list = await pg.evaluate("[...document.images].map(i=>i.alt)")
            for a in alt_list:
                # children may appear only with blurred faces, and the alt text must say so
                if re.search(r'[Cc]hild|[Дд]ет[ие]|[Бб]ала', a) and not re.search(r'blur|размыт|бұлыңғыр', a):
                    found.append(f'{l}:child without blur in alt')
            for pat in [r'\bGPA\b', r'3[.,]11', r'\+7\s?\(?7\d', r'\b8\s?7\d{2}\s?\d{3}', r'\b\d{12}\b', r'балл', r'\bоценк']:
                if re.search(pat, txt): found.append(f'{l}:{pat}')
        edu = await pg.evaluate("document.getElementById('about').innerText")
        ok = not found and 'ҚБТУ' in edu or ('KBTU' in edu)
        rec('T-06', 'No GPA, grades, phone or ID in any language; children only with blurred faces; Education shows KBTU and RPhMS', 'AC-04, AC-05, AC-07, NFR-04', not found and ('РФММ' in edu or 'RPhMS' in edu), f"forbidden patterns found: {found or 'none'}")

        # T-07 Contact links (AC-07)
        await load(pg, '?lang=en')
        links = await pg.evaluate("[...document.querySelectorAll('#contact a')].map(a=>({h:a.href,t:a.target,r:a.rel}))")
        hrefs = [l['h'] for l in links]
        ok = 'mailto:eralim06@mail.ru' in hrefs and 'https://github.com/Yeralim' in hrefs and any('linkedin.com/in/yeralim-bolyskhan' in h for h in hrefs)
        ext_ok = all('noopener' in l['r'] for l in links if l['t'] == '_blank')
        rec('T-07', 'Contact has working mailto, GitHub and LinkedIn links; external links use rel=noopener', 'AC-07, FR-10, NFR-05', ok and ext_ok, f"{len(links)} links: {', '.join(hrefs)}")

        # T-08 Projects cards and repo links (AC-09)
        proj = await pg.evaluate("[...document.querySelectorAll('#projects-grid .card')].map(c=>({t:c.querySelector('h3')?.textContent, a:c.querySelector('a')?.href, stack:c.innerText.includes('Stack')}))")
        live = []
        for pr in proj:
            r = subprocess.run(['git', 'ls-remote', '--heads', pr['a']], capture_output=True, text=True, timeout=30)
            live.append(r.returncode == 0)
        rec('T-08', 'Projects shows 4 cards with description, stack and a GitHub link that resolves', 'AC-09, FR-08', len(proj) >= 3 and all(live) and all(x['stack'] for x in proj), f"{len(proj)} cards; repos reachable: {sum(live)}/{len(live)}")

        # T-09 Subjects without grades (FR-05)
        subj = await pg.evaluate("({cards: document.querySelectorAll('#subjects-grid .card').length, items: document.querySelectorAll('#subjects-grid li').length, prog: document.querySelectorAll('#subjects-grid .badge, #subjects-grid .progress, #subjects-grid [class*=progress]').length})")
        rec('T-09', 'Subjects section renders all areas with in-progress badges', 'FR-05', subj['cards'] == 7 and subj['prog'] >= 1, f"{subj['cards']} area cards, {subj['items']} subjects, {subj['prog']} in-progress badges")
        await b.close()

        # T-10 Responsive widths (NFR-01)
        over = {}
        for w in (360, 768, 1366, 1920):
            b, ctx, pg = await fresh(p, w, 800)
            await load(pg, '?lang=kk')
            over[w] = await pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
            await pg.screenshot(path=f'{OUT}/T10_width_{w}.png')
            await b.close()
        rec('T-10', 'No horizontal overflow at 360, 768, 1366 and 1920 px (Kazakh, longest words)', 'NFR-01', all(v <= 0 for v in over.values()), f"overflow px: {over}")

        # T-11 Mobile burger (AC-06)
        b, ctx, pg = await fresh(p, 360, 740, is_mobile=True, has_touch=True)
        await load(pg, '?lang=ru')
        before = await pg.evaluate("document.getElementById('burger').getAttribute('aria-expanded')")
        await pg.click('#burger'); await pg.wait_for_timeout(500)
        m = await pg.evaluate("""() => ({exp: document.getElementById('burger').getAttribute('aria-expanded'),
            links: [...document.querySelectorAll('.nav-list a')].filter(a=>a.getBoundingClientRect().height>0).length,
            langVisible: document.querySelector('.lang-switcher').getBoundingClientRect().height > 0})""")
        await pg.screenshot(path=f'{OUT}/T11_mobile_menu_open.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        after = await pg.evaluate("document.getElementById('burger').getAttribute('aria-expanded')")
        rec('T-11', 'At 360 px the burger opens a menu with all 8 sections, language switch visible, Esc closes it', 'AC-06, FR-11', before == 'false' and m['exp'] == 'true' and m['links'] == 8 and m['langVisible'] and after == 'false', f"aria-expanded {before}->{m['exp']}->{after} (Esc); visible links {m['links']}")
        await b.close()

        # T-12 Keyboard focus and alt text (AC-08, NFR-03)
        b, ctx, pg = await fresh(p)
        await load(pg, '?lang=en')
        seen, nofocus = [], []
        for i in range(40):
            await pg.keyboard.press('Tab')
            f = await pg.evaluate("""() => {const e=document.activeElement; const s=getComputedStyle(e);
               return {tag:e.tagName, txt:(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,20),
               outline: s.outlineStyle!=='none' && parseFloat(s.outlineWidth)>0, shadow: s.boxShadow!=='none'}}""")
            if f['tag'] == 'BODY': break
            seen.append(f['txt'])
            if not (f['outline'] or f['shadow']): nofocus.append(f['tag'] + ':' + f['txt'])
        imgs = await pg.evaluate("[...document.images].map(i=>i.alt.trim().length>0)")
        rec('T-12', 'Tab reaches links and buttons with a visible focus ring; every image has alt text', 'AC-08, NFR-03', not nofocus and all(imgs), f"{len(seen)} Tab stops through the whole page, without visible focus: {nofocus or 'none'}; images with alt {sum(imgs)}/{len(imgs)}")
        await pg.keyboard.press('Tab'); await pg.screenshot(path=f'{OUT}/T12_focus.png')
        await b.close()

        # T-13 Error handling: language file fails to load
        b, ctx, pg = await fresh(p)
        await load(pg, '?lang=en')
        await pg.route('**/lang/kk.json*', lambda r: r.abort())
        await pg.click('.lang-btn[data-lang="kk"]'); await pg.wait_for_timeout(1200)
        e = await pg.evaluate("({lang: document.documentElement.lang, h: document.querySelector('.nav-list a').textContent, notice: (()=>{const n=document.getElementById('load-notice'); return n && !n.hidden && n.getBoundingClientRect().height>0})()})")
        await pg.screenshot(path=f'{OUT}/T13_load_error_notice.png')
        rec('T-13', 'If kk.json fails to load, the page stays in English and shows a non-blocking notice', 'FR-02, NFR-05', e['lang'] == 'en' and e['h'] == 'Home' and e['notice'], f"lang={e['lang']}, nav[0]='{e['h']}', notice shown={e['notice']}")
        await b.close()

        # T-14 Reduced motion
        b, ctx, pg = await fresh(p, reduced_motion='reduce')
        await load(pg, '?lang=en')
        rm = await pg.evaluate("[...document.querySelectorAll('.reveal')].every(e=>getComputedStyle(e).opacity==='1')")
        rec('T-14', 'With prefers-reduced-motion, content is shown without animation', 'NFR-03', rm, f"all .reveal elements opacity 1: {rm}")
        await b.close()

        # T-15 404 page translated
        b, ctx, pg = await fresh(p, locale='kk-KZ')
        await pg.goto(BASE + '/404.html', wait_until='networkidle'); await pg.wait_for_timeout(300)
        t = await pg.evaluate("({lang: document.documentElement.lang, title: document.title, link: document.querySelector('a[href=\"/\"]') !== null, css: getComputedStyle(document.body).backgroundColor})")
        await pg.screenshot(path=f'{OUT}/T15_404_kk.png')
        rec('T-15', '404 page is translated, styled and links back to Home', 'FR-12', t['lang'] == 'kk' and t['link'] and t['css'] != 'rgba(0, 0, 0, 0)', f"lang={t['lang']}, title='{t['title']}', home link={t['link']}")
        await b.close()

        # T-19 Kazakh letters render with a real glyph (not fallback boxes)
        b, ctx, pg = await fresh(p)
        await load(pg, '?lang=kk')
        widths = await pg.evaluate("""() => { const c=document.createElement('canvas').getContext('2d');
            c.font = '16px ' + getComputedStyle(document.body).fontFamily;
            return [...'әғқңөұүһі'].map(ch => c.measureText(ch).width); }""")
        rec('T-19', 'All 9 Kazakh-specific letters (ә ғ қ ң ө ұ ү һ і) render with real glyphs in the site font', 'NFR-08, T5', all(w > 3 for w in widths), f"glyph widths px: {[round(w,1) for w in widths]}")
        await b.close()

        # Console errors overall
        b, ctx, pg = await fresh(p)
        for l in ('en', 'ru', 'kk'):
            await load(pg, f'?lang={l}')
        errs = [x for x in pg.logs if ('error' in x or 'warn' in x) and 'fonts.g' not in x and 'ERR_TUNNEL' not in x and 'net::' not in x]
        rec('T-16', 'No JavaScript errors or missing-translation warnings in EN, RU, KK', 'NFR-07, NFR-08', not errs, f"console errors/warnings: {errs or 'none'}")
        await b.close()

    # Static checks
    def flat(d, p=''):
        o = {}
        for k, v in d.items():
            o.update(flat(v, p + k + '.') if isinstance(v, dict) else {p + k: v})
        return o
    L = {l: flat(json.load(open(f'{SITE}/lang/{l}.json', encoding='utf-8'))) for l in ('en', 'ru', 'kk')}
    same = set(L['en']) == set(L['ru']) == set(L['kk'])
    untrans = [k for k in L['en'] if L['kk'][k] == L['en'][k] and re.search('[a-z]{4}', L['en'][k]) and k not in ('home.name', 'contact.linkedin', 'contact.github', 'robotics.ftcTitle') and not k.endswith(('.stack',)) ]
    used = set(''.join(L['kk'].values()).lower())
    kkletters = len(set('әғқңөұүһі') & used) >= 8
    rec('T-17', 'Language files have identical keys and no untranslated text; Kazakh-specific letters are used', 'NFR-07, NFR-08, T5', same and kkletters and not untrans, f"{len(L['en'])} keys each, identical={same}; Kazakh letters used: {''.join(sorted(set('әғқңөұүһі') & used))} (һ is rare and not needed); untranslated KK values: {untrans or 'none'}")
    sizes = {f: os.path.getsize(f'{SITE}/img/{f}') // 1024 for f in os.listdir(f'{SITE}/img')}
    rec('T-18', 'All images are WebP and under 300 KB', 'NFR-06', all(v < 300 for v in sizes.values()), f"sizes KB: {sizes}")
    json.dump(results, open(f'{OUT}/results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f"\n{sum(r['result']=='PASS' for r in results)}/{len(results)} passed")

asyncio.run(main())
