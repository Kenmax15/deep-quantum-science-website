"""Builds the Deep Tech version of deep-quantum-science.com (specification V1.0, 10 December 2026).

    python tools/build_site.py

Source: tools/src/home-source.html, the home page as it was before this redesign (kept as the
backup and as the template: head and styles, contact form, scripts). It writes:

    site/index.html                 home page in the order of the specification
    site/technologies/index.html    the six strategic R&D areas
    site/products/index.html        catalogue with honest statuses
    site/research/index.html        foundations, publications, benchmarks, research lab
    site/services/index.html        consulting services (former home sections)
    site/company/index.html         mission, founder, partnerships, roadmap
    site/investors/index.html       investors and strategic partners

and gives every other page the new navigation and footer (tools/update_chrome.py).
All texts are in English and German; the existing language switch shows one of them.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
SRC = (ROOT / 'tools/src/home-source.html').read_text(encoding='utf-8')
OLD_TOOLS = (ROOT / 'tools/src/tools-section.html').read_text(encoding='utf-8')
BASE = 'https://deep-quantum-science.com'


def t(en, de):
    """Both languages; the page's language switch shows one."""
    return f'<span class="en">{en}</span><span class="de">{de}</span>'


def absolutize(html):
    """Relative links of the home page become root links, so they work from any folder."""
    html = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:|data:|javascript:)([^"]+)"', r'\1="/\2"', html)
    html = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ', '.join(
        ('/' + p.strip() if not p.strip().startswith(('/', 'http')) else p.strip()) for p in m.group(1).split(',')) + '"', html)
    html = re.sub(r"url\((['\"]?)(?!https?:|/|data:)assets/", r"url(\1/assets/", html)
    return html


def section(html, sid):
    m = re.search(r'<section[^>]*id="%s"[^>]*>.*?</section>' % sid, SRC, re.S)
    assert m, sid
    return m.group(0)


# ---------------------------------------------------------------- shared parts
HEAD = SRC[:SRC.index('</head>')]
SCRIPTS = SRC[SRC.index('</footer>') + len('</footer>'):SRC.index('</body>')]
CONTACT = section(SRC, 'kontakt')

NAV_ITEMS = [
    ('/technologies/', 'Technologies', 'Technologien'),
    ('/products/', 'Products', 'Produkte'),
    ('/research/', 'Research', 'Forschung'),
    ('/services/', 'Services', 'Dienstleistungen'),
    ('/company/', 'Company', 'Unternehmen'),
    ('/investors/', 'Investors', 'Investoren'),
    ('/blog/', 'Insights', 'Einblicke'),
]
SIGNATURE = t('Research · Technology · Innovation', 'Forschung · Technologie · Innovation')


def nav_links():
    items = '\n'.join(f'      <a href="{h}">{t(en, de)}</a>' for h, en, de in NAV_ITEMS)
    return (items + '\n      <button type="button" class="links-theme" id="theme-toggle-2">' + t('Light / dark mode', 'Hell / Dunkel') + '</button>'
            '\n      <a href="/#kontakt" class="links-contact">' + t('Contact', 'Kontakt') + '</a>')


FOOTER = f'''<footer>
  <div class="wrap foot">
    <div class="foot-brand">
      <b>Deep Quantum Science</b>
      <span>{t('Regensburg · Germany', 'Regensburg · Deutschland')}</span>
      <span>© <span id="year">2026</span> Deep Quantum Science</span>
      <span class="motto">The future is you!</span>
    </div>
    <nav class="foot-links" aria-label="{'Footer'}">
      {''.join(f'<a href="{h}">{t(en, de)}</a>' for h, en, de in NAV_ITEMS[:6])}<a href="/#kontakt">{t('Contact', 'Kontakt')}</a>
    </nav>
    <div class="legal"><a href="/impressum">{t('Legal notice', 'Impressum')}</a><a href="/datenschutz">{t('Privacy', 'Datenschutz')}</a><a href="/terms">{t('Terms', 'AGB')}</a></div>
    <div class="social">
      <a href="https://www.linkedin.com/in/maseim-bassis-kenmoe-22077" target="_blank" rel="noopener">LinkedIn</a>
      <a href="https://www.youtube.com/@DeepQuantumScience" target="_blank" rel="noopener">YouTube</a>
      <a href="https://www.facebook.com/profile.php?id=61573518324805" target="_blank" rel="noopener">Facebook</a>
    </div>
  </div>
</footer>'''


def page_nav(cta_href='/#kontakt'):
    nav = SRC[SRC.index('<nav class="nav"'):SRC.index('</nav>', SRC.index('<nav class="nav"')) + len('</nav>')]
    nav = re.sub(r'(<div class="links" id="nav-links">).*?(\n    </div>)', lambda m: m.group(1) + '\n' + nav_links() + m.group(2), nav, count=1, flags=re.S)
    nav = re.sub(r'<small>.*?</small>', '<small>' + SIGNATURE + '</small>', nav, count=1, flags=re.S)
    nav = nav.replace('<a class="brand" href="#top"', '<a class="brand" href="/"')
    nav = re.sub(r'<a class="btn btn-primary" href="#kontakt">.*?</a>',
                 f'<a class="btn btn-primary" href="{cta_href}">' + t('Contact', 'Kontakt') + '</a>', nav, count=1, flags=re.S)
    return absolutize(nav)


def head(path, title, desc):
    h = HEAD
    url = BASE + path
    h = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h, count=1)
    h = h.replace('sober.css?v=6', 'sober.css?v=6">\n<link rel="stylesheet" href="/assets/site.css?v=24')
    return absolutize(h)


SKIP_LINK = '<a class="skip" href="#main"><span class="en">Skip to content</span><span class="de">Zum Inhalt springen</span></a>'


import build_css  # noqa: E402

CSS_BLOCKS = {build_css.squeeze(b) for b in build_css.source_blocks()}
# Inter (Latin) is the face of every page; the older preloads of IBM Plex Sans and Alegreya fetched fonts
# no page draws any more, so theme_head() swaps them for this one.
FONT_PRELOADS = ''.join(f'<link rel="preload" href="/assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n'
                        for f in ('inter',))
OLD_PRELOADS = ''.join(f'<link rel="preload" href="/assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n'
                       for f in ('plex-sans', 'alegreya'))


def shared_css(html):
    """Pages carrying the homepage's inline styles get the cached /assets/base.css instead. Idempotent."""
    head_end = html.find('</head>')
    if head_end < 0 or '/assets/base.css' in html[:head_end]:
        return html
    head, rest = html[:head_end], html[head_end:]
    shared = [m for m in re.finditer(r'<style[^>]*>(.*?)</style>\n?', head, re.S)
              if build_css.squeeze(m.group(1)) in CSS_BLOCKS]
    if not any(len(m.group(1)) > 20000 for m in shared):      # not a page built on the homepage's styles
        return html
    katex_re = r'<link rel="stylesheet" href="/?assets/katex/katex.min.css">\n?'
    katex = re.search(katex_re, head)
    marker = '\x00CSS\x00'
    for i, m in enumerate(reversed(shared)):
        head = head[:m.start()] + (marker if i == len(shared) - 1 else '') + head[m.end():]
    head = re.sub(katex_re, '', head)
    head = re.sub(r'<link rel="stylesheet" href="/assets/(sober|site)\.css\?v=\d+">\n?', '', head)
    link = ('<link rel="stylesheet" href="/assets/katex/katex.min.css">\n' if katex else '') + FONT_PRELOADS + \
        f'<link rel="stylesheet" href="/assets/base.css?v={build_css.version()}">\n'
    return head.replace(marker, link, 1) + rest


TEXT_SKIP = ('script', 'style', 'pre', 'code', 'textarea')


def _text_pass(body):
    """Typography in visible text only: no middle-dot meta strings, typographic apostrophes."""
    parts = re.split(r'(<[^>]+>)', body)
    skip = 0
    for i, part in enumerate(parts):
        if part.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', part)
            if m and m.group(2).lower() in TEXT_SKIP:
                skip += -1 if m.group(1) else (0 if part.endswith('/>') else 1)
            continue
        if skip or not part.strip():
            continue
        part = re.sub(r'\s*(?:&nbsp;)?\u00b7(?:&nbsp;)?\s*', ', ', part)
        part = re.sub(r"(?<=\w)'(?=\w)", '\u2019', part)
        parts[i] = part
    return ''.join(parts)


def _mark():
    """Adiabatic energies of the three-level Landau-Zener problem (tools/logo_mark.py), with the state as a ball."""
    import logo_mark
    lev, dia, (bx, by) = logo_mark.paths()
    return ('<svg class="mark" viewBox="0 0 100 100" width="36" height="36" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'<path class="dia" d="{dia}"/>' + ''.join(f'<path class="lev" d="{d}"/>' for d in lev)
            + f'<circle class="st" cx="{bx:.1f}" cy="{by:.1f}" r="7"/></svg>')


MARK_SVG = _mark()


# Headings carry their key words in the accent ("The future is you" style), in both languages.
ACCENTS = [
    ('Computed here', 'Computed <span class="mint">here.</span>'), ('Hier berechnet', 'Hier <span class="mint">berechnet.</span>'),
    ('Our Technologies', 'Our <span class="mint">Technologies</span>'), ('Unsere Technologien', 'Unsere <span class="mint">Technologien</span>'),
    ('Our Scientific Foundations', 'Our Scientific <span class="mint">Foundations</span>'),
    ('Unsere wissenschaftlichen Grundlagen', 'Unsere wissenschaftlichen <span class="mint">Grundlagen</span>'),
    ('Technology Roadmap', 'Technology <span class="mint">Roadmap</span>'), ('Technologie-Roadmap', 'Technologie-<span class="mint">Roadmap</span>'),
    ('Partnerships &amp; Investors', 'Partnerships &amp; <span class="mint">Investors</span>'),
    ('Partnerschaften &amp; Investoren', 'Partnerschaften &amp; <span class="mint">Investoren</span>'),
    ('Five ways we support your team.', 'Five ways we support <span class="mint">your team.</span>'),
    ('Fünf Wege, wie wir Ihr Team unterstützen.', 'Fünf Wege, wie wir <span class="mint">Ihr Team</span> unterstützen.'),
    ('Connecting research and practice.', 'Connecting research <span class="mint">and practice.</span>'),
    ('Forschung und Praxis verbinden.', 'Forschung und <span class="mint">Praxis</span> verbinden.'),
    ('For teams who want more from their data.', 'For teams who want <span class="mint">more from their data.</span>'),
    ('Für Teams, die mehr aus ihren Daten machen wollen.', 'Für Teams, die <span class="mint">mehr aus ihren Daten</span> machen wollen.'),
    ('From the first question to the result.', 'From the first question <span class="mint">to the result.</span>'),
    ('Von der ersten Frage bis zum Ergebnis.', 'Von der ersten Frage <span class="mint">bis zum Ergebnis.</span>'),
    ('Research tools we build with our clients.', 'Research tools we build <span class="mint">with our clients.</span>'),
    ('Forschungswerkzeuge, die wir mit unseren Kunden entwickeln.', 'Forschungswerkzeuge, die wir <span class="mint">mit unseren Kunden</span> entwickeln.'),
    ('Products and projects', 'Products <span class="mint">and projects</span>'), ('Produkte und Projekte', 'Produkte <span class="mint">und Projekte</span>'),
    ('Our Mission', 'Our <span class="mint">Mission</span>'), ('Unsere Mission', 'Unsere <span class="mint">Mission</span>'),
    ('Investing in the Future of Scientific Computing', 'Investing in the <span class="mint">Future</span> of Scientific Computing'),
    ('Investieren in die Zukunft des wissenschaftlichen Rechnens', 'Investieren in die <span class="mint">Zukunft</span> des wissenschaftlichen Rechnens'),
    ('Investment &amp; Strategic Partnerships', 'Investment &amp; <span class="mint">Strategic Partnerships</span>'),
    ('Investitionen &amp; strategische Partnerschaften', 'Investitionen &amp; <span class="mint">strategische Partnerschaften</span>'),
    ('Services', '<span class="mint">Services</span>'), ('Dienstleistungen', '<span class="mint">Dienstleistungen</span>'),
    ('Products', '<span class="mint">Products</span>'), ('Produkte', '<span class="mint">Produkte</span>'),
    ('Insights', '<span class="mint">Insights</span>'), ('Einblicke', '<span class="mint">Einblicke</span>'),
]


def accents(html):
    return re.sub(r'<(h1|h2)([^>]*)>(.*?)</\1>', _acc, html, flags=re.S)


def _acc(m):
    inner = m.group(3)
    for plain, rich in ACCENTS:
        for lang in ('en', 'de'):
            inner = inner.replace(f'<span class="{lang}">{plain}</span>', f'<span class="{lang}">{rich}</span>')
    return f'<{m.group(1)}{m.group(2)}>{inner}</{m.group(1)}>'


def unslop(html):
    """Hallmark/Unslop pass, idempotent: no eyebrow labels (except the one in the home hero), no repeated
    kicker on the technology areas, no italic word in a heading, no signature line under the logo."""
    html = accents(html)
    html = re.sub(r'<p class="label">.*?</p>\s*', '', html, flags=re.S)
    html = re.sub(r'<p class="axis-kind">.*?</p>\s*', '', html, flags=re.S)
    html = re.sub(r'<img src="[./]*assets/logo-nav\.webp"[^>]*>', lambda m: MARK_SVG, html)
    # an older drawing of the mark, already inline in a page, is replaced by the current one (keeping its size)
    html = re.sub(r'<svg class="mark" viewBox="0 0 100 100" width="(\d+)" height="\1".*?</svg>',
                  lambda m: MARK_SVG.replace('width="36" height="36"', f'width="{m.group(1)}" height="{m.group(1)}"'), html, flags=re.S)
    html = re.sub(r'<img fetchpriority="high" src="/assets/logo\.webp"[^>]*>', lambda m: MARK_SVG.replace('width="36" height="36"', 'width="200" height="200"'), html)
    html = re.sub(r'<em class="mint">(.*?)</em>', r'<span class="mint">\1</span>', html, flags=re.S)
    html = re.sub(r'(<a[^>]*class="brand"[^>]*>(?:(?!</a>).)*?)<small>.*?</small>', r'\1', html, count=1, flags=re.S)
    b = html.find('<body')
    if b > 0:
        html = html[:b] + _text_pass(html[b:])
    return html


# Right after <meta charset>: the colour scheme the browser paints before any stylesheet (the site is dark
# unless the visitor chose light), and the visitor's stored choices (theme, paused animations) applied before
# the first paint, so a light-theme visitor never sees a dark flash. nav.js keeps the meta in step afterwards.
THEME_HEAD = ('<meta name="color-scheme" content="dark">\n'
              '<script>try{var d=document.documentElement,t=localStorage.getItem("dqs-theme");'
              'if(t==="light"||t==="dark"){d.dataset.theme=t;document.querySelector(\'meta[name="color-scheme"]\').content=t}'
              'if(localStorage.getItem("dqs-motion")==="paused")d.dataset.motion="paused"}catch(e){}</script>')


def theme_head(html):
    if 'name="color-scheme"' not in html:
        html = re.sub(r'(<meta charset="utf-8">)', lambda m: m.group(1) + '\n' + THEME_HEAD, html, count=1, flags=re.I)
    html = html.replace(OLD_PRELOADS, FONT_PRELOADS)
    return html.replace('<meta name="theme-color" content="#0e082c">', '<meta name="theme-color" content="#0b0b0c">')


def harden(html):
    """Shared stylesheet, skip link right after <body> and the target id on <main> (WCAG 2.4.1). Idempotent."""
    html = unslop(html)
    html = shared_css(html)
    html = theme_head(html)
    if 'class="skip"' not in html:
        html = html.replace('<body>', '<body>\n' + SKIP_LINK, 1)
    if 'id="main"' not in html:
        html = re.sub(r'<main(?=[\s>])', '<main id="main"', html, count=1)
    return html


def write(path, title, desc, body, jsonld=None):
    extra = f'\n<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    html = head(path, title, desc) + extra + '\n</head>\n<body>\n' + page_nav() + '\n' + body + '\n' + FOOTER + absolutize(SCRIPTS) + '</body>\n</html>\n'
    html = harden(html)
    out = SITE / (path.strip('/') + '/index.html' if path != '/' else 'index.html')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print('wrote', out.relative_to(ROOT))


def page_head(label, h1, lead, visual='wave'):
    # visual: 'wave' (the interference wave) or 'mark3d' (the logo's spectrum in cavalier perspective, assets/mark3d.js)
    # 'key' (the logo as a solid, lit piece casting its shadow, like a wrench, assets/mark-key.js)
    canvas = {'mark3d': '<canvas class="mark3d" aria-hidden="true"></canvas><script src="/assets/mark3d.js?v=2" defer></script>',
              'key': '<canvas class="mark3d mark-key" aria-hidden="true"></canvas><script src="/assets/mark-key.js?v=4" defer></script>',
              }.get(visual, '<canvas id="wave" aria-hidden="true"></canvas>')
    visual = 'mark3d' if visual == 'key' else visual
    return f'''<header class="p-head p-head-{visual}">{canvas}<div class="wrap">
  <p class="label">{label}</p>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
</div></header>'''


# ---------------------------------------------------------------- content: six R&D areas
AXES = [
    ('verified', 'Verified Scientific Computing', 'Verifizierbares wissenschaftliches Rechnen',
     'Mathematical verification, error detection and reproducible scientific calculations.',
     'Mathematische Überprüfung, Fehlererkennung und reproduzierbare wissenschaftliche Berechnungen.'),
    ('compiler', 'Scientific Computing &amp; Physics Compiler', 'Wissenschaftliches Rechnen &amp; Physik-Compiler',
     'Advanced algorithms for symbolic and numerical modelling of physical systems.',
     'Algorithmen zur symbolischen und numerischen Modellierung physikalischer Systeme.'),
    ('quantum-control', 'Quantum Simulation &amp; Control', 'Quantensimulation &amp; Quantenkontrolle',
     'Computational methods for quantum dynamics, simulation and optimal control.',
     'Rechenmethoden für Quantendynamik, Simulation und optimale Steuerung.'),
    ('sensing', 'Quantum Sensing', 'Quantensensorik',
     'Computational design and optimisation of quantum sensing protocols.',
     'Rechnergestützter Entwurf und Optimierung quantenbasierter Messprotokolle.'),
    ('discovery', 'Automated Scientific Discovery', 'Automatisierte wissenschaftliche Entdeckung',
     'Discovery of mathematical models through data, physical laws and symbolic reasoning.',
     'Identifikation mathematischer Modelle aus Daten, physikalischen Gesetzen und symbolischem Schließen.'),
    ('virtual-labs', 'Virtual Laboratories &amp; Digital Twins', 'Virtuelle Labore &amp; digitale Zwillinge',
     'Virtual environments for modelling and exploring complex physical systems.',
     'Virtuelle Umgebungen zur Modellierung und Untersuchung komplexer physikalischer Systeme.'),
]
AXIS_NAME = {k: (en, de) for k, en, de, _, _ in AXES}
AREA = t('Strategic R&amp;D area', 'Strategischer F&amp;E-Bereich')


def axis_cards(link_to_page):
    out = []
    for k, en, de, den, dde in AXES:
        head_ = f'<a href="/technologies/#{k}">{t(en, de)}</a>' if link_to_page else t(en, de)
        out.append(f'<article class="axis" id="{"" if link_to_page else k}"><p class="axis-kind">{AREA}</p><h3>{head_}</h3><p>{t(den, dde)}</p></article>'.replace(' id=""', ''))
    return '<div class="axes">' + ''.join(out) + '</div>'


# ---------------------------------------------------------------- content: works and their potential use
# Titles checked against the publication list of the site (19 entries); links as listed there.
WORKS = [
    ('Dirac representation for lattice spin operators: spin-1/2 and spin-1 cases', 'https://doi.org/10.1016/j.physb.2026.419578',
     'Physica B (2026)', 'peer', 'Quantum simulation engine', 'Quantensimulations-Engine', 'quantum-control'),
    ('A fast iterative algorithm for near-diagonal eigenvalue problems', None,
     'SIAM J. Matrix Anal. Appl. (2022)', 'peer', 'Advanced eigensolvers', 'Fortgeschrittene Eigenwertlöser', 'compiler'),
    ('SU(3) Landau–Zener interferometry', 'https://doi.org/10.1209/0295-5075/104/57004',
     'EPL (2013)', 'peer', 'Multilevel quantum control', 'Mehrniveau-Quantenkontrolle', 'quantum-control'),
    ('The finite time multi-level SU(2) Landau–Zener problems: exact analytical results', None,
     'J. Phys. A: Math. Theor.', 'peer', 'Analytical quantum dynamics', 'Analytische Quantendynamik', 'quantum-control'),
    ('Periodically driven three-level systems', 'https://doi.org/10.1103/PhysRevB.94.125101',
     'Phys. Rev. B (2016)', 'peer', 'Qutrit simulation', 'Qutrit-Simulation', 'quantum-control'),
    ('Dynamical perturbation theory for eigenvalue problems', 'https://arxiv.org/abs/2002.12872',
     'arXiv:2002.12872 (2020)', 'preprint', 'Symbolic computational engine', 'Symbolische Rechen-Engine', 'compiler'),
]
STATUS = {'peer': t('Peer-reviewed', 'Begutachtet'), 'preprint': t('Preprint', 'Preprint')}


def works_table():
    rows = []
    for title, url, venue, st, en, de, ax in WORKS:
        ttl = f'<a href="{url}" target="_blank" rel="noopener">{title}<span class="ext" aria-hidden="true"> ↗</span></a>' if url else title
        rows.append(f'<tr><td><b>{ttl}</b><small>{venue} · {STATUS[st]}</small></td><td>{t(en, de)}</td>'
                    f'<td><a href="/technologies/#{ax}">{t(*AXIS_NAME[ax])}</a></td></tr>')
    return (f'<div class="table-wrap"><table class="works"><thead><tr><th>{t("Work", "Arbeit")}</th><th>{t("Potential application", "Mögliche Anwendung")}</th>'
            f'<th>{t("Technology area", "Technologiebereich")}</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


# ---------------------------------------------------------------- content: products
AVAILABLE = [
    ('/manuscript', 'DeepQ Manuscript', t('Available', 'Verfügbar'), 'ok',
     t('Scientific document conversion. Convert Word and LaTeX documents while preserving equations and references. Runs on your own computer (Windows). Free trial, licence 29,99 €.',
       'Wissenschaftliche Dokumentkonvertierung zwischen Word und LaTeX unter Erhalt von Gleichungen und Literaturverweisen. Läuft auf Ihrem eigenen Rechner (Windows). Kostenlose Testversion, Lizenz 29,99 €.'),
     t('Explore DeepQ Manuscript', 'DeepQ Manuscript entdecken')),
    ('/paper2talk', 'Paper2Talk', t('Available', 'Verfügbar'), 'ok',
     t('Turns a scientific paper into a video conversation between two presenters, checked sentence by sentence against the paper. Windows and Linux. Free trial, licence 29,99 €.',
       'Macht aus einem wissenschaftlichen Artikel ein Video-Gespräch zweier Moderatoren, Satz für Satz am Artikel überprüft. Windows und Linux. Kostenlose Testversion, Lizenz 29,99 €.'),
     t('Explore Paper2Talk', 'Paper2Talk entdecken')),
    ('/arxiv-digest', 'arXiv digest', t('Free service', 'Kostenloser Dienst'), 'ok',
     t('Each weekday, the new arXiv papers closest to your research, by email in your language. No account needed.',
       'Jeden Werktag die neuen arXiv-Artikel, die Ihrer Forschung am nächsten sind, per E-Mail in Ihrer Sprache. Ohne Konto.'),
     t('Subscribe for free', 'Kostenlos abonnieren')),
]
FUTURE = [
    ('DeepQ Math Debugger', t('Concept &amp; R&amp;D', 'Konzept &amp; F&amp;E'), 'rd',
     t('Mathematical verification, detailed calculation sheets, Mathematica and SymPy code generation, and suggested corrections.',
       'Mathematische Überprüfung, detaillierte Rechenblätter, Codegenerierung für Mathematica und SymPy sowie Korrekturvorschläge.'), 'verified'),
    ('DeepQ Physics Compiler', t('Planned research project', 'Geplantes Forschungsprojekt'), 'plan',
     t('Transforming physical models into computational algorithms.', 'Überführung physikalischer Modelle in Rechenalgorithmen.'), 'compiler'),
    ('DeepQ Quantum Studio', t('Planned research project', 'Geplantes Forschungsprojekt'), 'plan',
     t('Simulation and control of quantum systems.', 'Simulation und Steuerung quantenmechanischer Systeme.'), 'quantum-control'),
    ('DeepQ Discovery Engine', t('Long-term research initiative', 'Langfristige Forschungsinitiative'), 'plan',
     t('Automated discovery of scientific models.', 'Automatisierte Entdeckung wissenschaftlicher Modelle.'), 'discovery'),
]
COLLAB = t('Discuss a collaboration', 'Zusammenarbeit besprechen')


def product_cards(level='h3'):
    av = ''.join(f'<article class="prodcard"><p class="status st-{cls}">{st}</p><{level}>{name}</{level}><p>{txt}</p>'
                 f'<a class="btn btn-ghost" href="{href}">{cta}<span class="arr" aria-hidden="true">→</span></a></article>'
                 for href, name, st, cls, txt, cta in AVAILABLE)
    fu = ''.join(f'<article class="prodcard future"><p class="status st-{cls}">{st}</p><{level}>{name}</{level}><p>{txt}</p>'
                 f'<p class="axis-link">{t("Technology area:", "Technologiebereich:")} <a href="/technologies/#{ax}">{t(*AXIS_NAME[ax])}</a></p>'
                 f'<a class="quiet" href="/?topic=partnership#kontakt">{COLLAB} →</a></article>'
                 for name, st, cls, txt, ax in FUTURE)
    return av, fu


# ---------------------------------------------------------------- content: roadmap
ROADMAP = [
    ('I', t('Scientific Computing', 'Wissenschaftliches Rechnen'),
     t('DeepQ Math Debugger and mathematical verification engine.', 'DeepQ Math Debugger und mathematische Prüfverfahren.')),
    ('II', t('Physics Engine', 'Physik-Engine'),
     t('DeepQ Physics Compiler and Spin Simulator.', 'DeepQ Physics Compiler und Spin-Simulator.')),
    ('III', t('Quantum Technologies', 'Quantentechnologien'),
     t('Quantum Control and Quantum Sensing, with experimental and industrial collaborations.', 'Quantenkontrolle und Quantensensorik mit experimentellen und industriellen Kooperationen.')),
    ('IV', t('Scientific Discovery', 'Wissenschaftliche Entdeckung'),
     t('Discovery Engine, Virtual Laboratories and Digital Twins.', 'Discovery Engine, virtuelle Labore und digitale Zwillinge.')),
]


def roadmap():
    items = ''.join(f'<li><span class="ph">{t("Phase", "Phase")} {n}</span><h3>{name}</h3><p>{txt}</p></li>' for n, name, txt in ROADMAP)
    note = t('Indicative roadmap, without promised dates. The order may change with research results, funding and collaborations. DeepQ Manuscript and Paper2Talk are the products available today.',
             'Indikative Roadmap ohne zugesagte Termine. Die Reihenfolge kann sich nach Forschungsergebnissen, Finanzierung und Kooperationen ändern. DeepQ Manuscript und Paper2Talk sind die heute verfügbaren Produkte.')
    return f'<ol class="roadmap">{items}</ol><p class="note">{note}</p>'


# ---------------------------------------------------------------- content: services
SERVICES4 = [
    ('Scientific Consulting', 'Wissenschaftliche Beratung',
     'Modelling, simulation and analysis of physical and technical problems, from the first question to a documented result.',
     'Modellierung, Simulation und Analyse physikalischer und technischer Fragestellungen, von der ersten Frage bis zum dokumentierten Ergebnis.'),
    ('Custom Scientific Software', 'Individuelle wissenschaftliche Software',
     'Numerical and symbolic software built for your problem, tested and handed over with its documentation.',
     'Numerische und symbolische Software für Ihre Fragestellung, getestet und mit Dokumentation übergeben.'),
    ('AI &amp; Data Science', 'KI &amp; Data Science',
     'Machine learning, deep learning and data analysis, from prototype to application.',
     'Machine Learning, Deep Learning und Datenanalyse, vom Prototyp bis zur Anwendung.'),
    ('Training', 'Schulungen',
     'Courses and talks on quantum physics, numerical methods and machine learning for teams and students.',
     'Kurse und Vorträge zu Quantenphysik, numerischen Methoden und Machine Learning für Teams und Studierende.'),
]
BOOK = t('Book a free consultation', 'Kostenloses Beratungsgespräch vereinbaren')


def services4(level='h3'):
    # level: h3 under a section heading (home), h2 right under the page's h1 (/services/)
    return '<div class="svc4">' + ''.join(f'<article><{level}>{t(en, de)}</{level}><p>{t(den, dde)}</p></article>' for en, de, den, dde in SERVICES4) + '</div>'


# ---------------------------------------------------------------- content: insights (three most recent articles)
BLOG = (SITE / 'blog/index.html').read_text(encoding='utf-8')
POSTS = re.findall(r'<a class="card" href="([^"]+)"><img[^>]*src="([^"]+)"[^>]*>.*?<time datetime="([^"]+)">([^<]+)</time>.*?<span class="en">([^<]+)</span><span class="de">([^<]+)</span>', BLOG, re.S)[:3]


def insights():
    cards = ''.join(f'<a class="ins" href="/blog/{h}"><img src="/blog/{img}" alt="" width="1280" height="720" loading="lazy" decoding="async">'
                    f'<time datetime="{dt}">{dl}</time><h3>{t(en, de)}</h3></a>' for h, img, dt, dl, en, de in POSTS)
    return f'<div class="insights">{cards}</div>'


# ---------------------------------------------------------------- the contact form gets an investment / partnership topic
def contact_section():
    c = CONTACT
    c = c.replace('<input type="radio" name="topic" id="cf-topic-other" value="other">',
                  '<input type="radio" name="topic" id="cf-topic-partner" value="partnership"><label for="cf-topic-partner">' + t('Investment or partnership', 'Investition oder Partnerschaft') + '</label>\n            '
                  '<input type="radio" name="topic" id="cf-topic-other" value="other">')
    c = c.replace('<span class="en" data-t="talk" hidden>Which event, audience and date?</span>',
                  '<span class="en" data-t="talk" hidden>Which event, audience and date?</span><span class="en" data-t="partnership" hidden>What would you like to discuss?</span><span class="de" data-t="partnership" hidden>Worüber möchten Sie sprechen?</span>', 1)
    c = re.sub(r'(<p class="hint" id="cf-msg-hint">)', r'\1<span class="en" data-t="partnership" hidden>Investment, joint research or a pilot project: a few sentences are enough. We treat every enquiry confidentially.</span><span class="de" data-t="partnership" hidden>Investition, gemeinsame Forschung oder ein Pilotprojekt: ein paar Sätze genügen. Wir behandeln jede Anfrage vertraulich.</span>', c, count=1)
    return absolutize(c)


# ================================================================ pages
STRIP = [
    ('verified', '/technologies/#verified', 'Verified computing', 'Verifizierbares Rechnen',
     'Calculations you can check and reproduce.', 'Berechnungen, die man prüfen und wiederholen kann.'),
    ('compiler', '/technologies/#compiler', 'Physics compiler', 'Physik-Compiler',
     'From equations to symbolic and numerical code.', 'Von Gleichungen zu symbolischem und numerischem Code.'),
    ('quantum', '/technologies/#quantum-control', 'Quantum technologies', 'Quantentechnologien',
     'Simulation, control and sensing of quantum systems.', 'Simulation, Steuerung und Sensorik von Quantensystemen.'),
    ('research', '/services/', 'Research services', 'Forschungsdienstleistungen',
     'Theory, numerics and scientific writing for your projects.', 'Theorie, Numerik und wissenschaftliches Schreiben für Ihre Projekte.'),
]
ICONS = {'verified': '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 4l13 5v10c0 9-6 15-13 17C13 34 7 28 7 19V9z"/><path d="M14 20l4.5 4.5L27 16"/></svg>', 'compiler': '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 11l-9 9 9 9M26 11l9 9-9 9M23 7l-6 26"/></svg>', 'quantum': '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><ellipse cx="20" cy="20" rx="16" ry="6.5"/><ellipse cx="20" cy="20" rx="16" ry="6.5" transform="rotate(60 20 20)"/><ellipse cx="20" cy="20" rx="16" ry="6.5" transform="rotate(120 20 20)"/><circle cx="20" cy="20" r="2.2" fill="currentColor"/></svg>', 'research': '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 5h8M17 5v11L7 32a2 2 0 0 0 2 3h22a2 2 0 0 0 2-3L23 16V5"/><path d="M11 26h18"/></svg>'}


def strip():
    items = ''.join(f'<li><a href="{href}">{ICONS[icon]}<b>{t(en, de)}</b><span class="d">{t(den, dde)}</span></a></li>'
                    for icon, href, en, de, den, dde in STRIP)
    return f'<section class="strip" aria-label="{"Our strengths"}"><div class="wrap"><ul>{items}</ul></div></section>'


FIGURES = [
    ('lzs-interference', t('Landau–Zener–Stückelberg interferometry', 'Landau-Zener-Stückelberg-Interferometrie'),
     t('Time-averaged occupation of a driven two-level system, against bias and driving amplitude.',
       'Zeitgemittelte Besetzung eines getriebenen Zweiniveausystems über Verstimmung und Treiberamplitude.')),
    ('floquet-quasienergies', t('Floquet quasienergies', 'Floquet-Quasienergien'),
     t('A periodically driven three-level (spin-1) system, against driving amplitude.',
       'Ein periodisch getriebenes Dreiniveausystem (Spin 1) über der Treiberamplitude.')),
    ('level-statistics-mbl', t('Ergodic or localized', 'Ergodisch oder lokalisiert'),
     t('Gap-ratio statistics of a disordered spin chain: Wigner–Dyson (bright) and Poisson (dark).',
       'Lückenverhältnisse einer ungeordneten Spinkette: Wigner-Dyson (hell) und Poisson (dunkel).')),
    ('kicked-rotor-phase-portrait', t('Phase portrait of a kicked rotor', 'Phasenporträt eines gekickten Rotors'),
     t('Stroboscopic map of a periodically kicked system: regular islands in a chaotic sea.',
       'Stroboskopische Abbildung eines periodisch gekickten Systems: reguläre Inseln im chaotischen Meer.')),
    ('multilevel-landau-zener', t('Multilevel avoided crossings', 'Vermiedene Kreuzungen, mehrere Niveaus'),
     t('Energy levels of a multilevel Landau–Zener model; dashed: the diabatic levels.',
       'Energieniveaus eines Mehrniveau-Landau-Zener-Modells; gestrichelt: die diabatischen Niveaus.')),
    ('rabi-chevron', t('Rabi oscillations', 'Rabi-Oszillationen'),
     t('Excited-state probability of a driven qubit, against detuning and time.',
       'Anregungswahrscheinlichkeit eines getriebenen Qubits über Verstimmung und Zeit.')),
]


def fig_img(slug, alt='', lazy=True, priority=False):
    """The figure in the dark theme and its light-paper twin; CSS shows the one that fits the theme."""
    load = ' fetchpriority="high"' if priority else (' loading="lazy"' if lazy else '')
    return (f'<img class="fig-dark" src="/assets/figures/{slug}.webp" alt="{alt}" width="720" height="720" decoding="async"{load}>'
            f'<img class="fig-light" src="/assets/figures/{slug}-light.webp" alt="{alt}" width="720" height="720" decoding="async" loading="lazy">')


HERO_FIGURE = 'lzs-interference'
GALLERY = ('level-statistics-mbl', 'kicked-rotor-phase-portrait', 'floquet-quasienergies')


def hero_figure():
    return f'<figure class="hero-fig" aria-hidden="true">{fig_img(HERO_FIGURE, lazy=False, priority=True)}</figure>'


def gallery():
    items = ''.join(f'''<figure class="fig"><a href="/research/#publications">{fig_img(slug, re.sub('<[^>]+>', ' ', title).strip())}</a>
      <figcaption><b>{title}</b><span>{cap}</span></figcaption></figure>''' for slug, title, cap in FIGURES if slug in GALLERY)
    return f'''<section class="block gallery" id="computed">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Computed here', 'Hier berechnet')}</h2>
      <p>{t('Every figure on this page comes from our own code, on the physics we publish.', 'Jede Abbildung auf dieser Seite stammt aus unserem eigenen Code, zur Physik, die wir veröffentlichen.')}</p></div>
    <div class="figs">{items}</div>
  </div>
</section>'''


def home():
    hero = f'''<header class="hero hero-one" id="top">
  {hero_figure()}
  <div class="wrap">
    <div class="hero-copy">
      <h1>{t('From fundamental physics to <span class="mint">working technology.</span>', 'Von der Grundlagenphysik zur <span class="mint">einsatzfähigen Technologie.</span>')}</h1>
      <p class="lead">{t('Scientific software and quantum technology, built on our own research.',
                          'Wissenschaftliche Software und Quantentechnologie, gebaut auf eigener Forschung.')}</p>
      <div class="cta-row">
        <a class="btn btn-primary" href="/technologies/">{t('Explore our technologies', 'Unsere Technologien entdecken')}</a>
        <a class="btn btn-ghost" href="#kontakt">{t('Contact', 'Kontakt')}</a>
      </div>
    </div>
    <div class="facts">
      <div class="fact"><b>19</b><a href="/research/#publications">{t('Scientific publications', 'Wissenschaftliche Publikationen')}</a></div>
      <div class="fact"><b>6</b><a href="/technologies/">{t('Strategic R&amp;D areas', 'Strategische F&amp;E-Bereiche')}</a></div>
      <div class="fact"><b>2</b><a href="/products/">{t('Software products available', 'Verfügbare Softwareprodukte')}</a></div>
    </div>
  </div>
</header>'''
    av, fu = product_cards()
    body = hero + f'''
<main>
{gallery()}
<section class="block" id="technologies">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Our Technologies', 'Unsere Technologien')}</h2>
      <p>{t('From Fundamental Research to Real-World Technology.', 'Von der Grundlagenforschung zur praktischen Technologie.')}</p></div>
    {axis_cards(True)}
    <p class="more"><a href="/technologies/">{t('All six technology areas', 'Alle sechs Technologiebereiche')} →</a></p>
  </div>
</section>

<section class="block" id="products">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Products', 'Produkte')}</h2>
      <p>{t('Software available today, and the research projects behind the next ones.', 'Heute verfügbare Software und die Forschungsprojekte für die nächsten.')}</p></div>
    <div class="prodgrid">{av}</div>
    <h3 class="sub">{t('Research projects', 'Forschungsprojekte')}</h3>
    <div class="prodgrid four">{fu}</div>
    <p class="more"><a href="/products/">{t('All products and projects', 'Alle Produkte und Projekte')} →</a></p>
  </div>
</section>

<section class="block" id="foundations">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Our Scientific Foundations', 'Unsere wissenschaftlichen Grundlagen')}</h2>
      <p>{t('From fundamental research to mathematical algorithms, computational technology and industrial applications.',
            'Von der Grundlagenforschung über mathematische Algorithmen und Rechentechnologien zu industriellen Anwendungen.')}</p></div>
    {works_table()}
    <p class="more"><a href="/research/">{t('Research, publications and benchmarks', 'Forschung, Publikationen und Benchmarks')} →</a></p>
  </div>
</section>

<section class="block" id="services">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Services', 'Dienstleistungen')}</h2>
      <p>{t('We also put our methods to work on your problems.', 'Unsere Methoden setzen wir auch für Ihre Fragestellungen ein.')}</p></div>
    {services4()}
    <div class="cta-row"><a class="btn btn-primary" href="#kontakt">{BOOK}<span class="arr" aria-hidden="true">→</span></a>
      <a class="btn btn-ghost" href="/services/">{t('All services', 'Alle Dienstleistungen')}</a></div>
  </div>
</section>

<section class="block" id="roadmap">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Technology Roadmap', 'Technologie-Roadmap')}</h2></div>
    {roadmap()}
  </div>
</section>

<section class="block" id="partners">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Partnerships &amp; Investors', 'Partnerschaften &amp; Investoren')}</h2></div>
    <div class="duo">
      <a class="duo-card" href="/company/#partnerships"><h3>{t('Partnerships', 'Partnerschaften')}</h3>
        <p>{t('Joint research, computational technology and pilot projects with universities, research institutions and industry.', 'Gemeinsame Forschung, Rechentechnologien und Pilotprojekte mit Hochschulen, Forschungseinrichtungen und Industrie.')}</p><span class="duo-go">{t('Partner with us', 'Mit uns zusammenarbeiten')} →</span></a>
      <a class="duo-card" href="/investors/"><h3>{t('Investors', 'Investoren')}</h3>
        <p>{t('Early-stage Deep Tech funding and strategic partnerships for next-generation scientific technologies.', 'Frühphasenfinanzierung im Deep-Tech-Bereich und strategische Partnerschaften für wissenschaftliche Technologien der nächsten Generation.')}</p><span class="duo-go">{t('For investors', 'Für Investoren')} →</span></a>
    </div>
  </div>
</section>

<section class="block" id="insights">
  <div class="wrap">
    <div class="sec-head"><h2>{t('Insights', 'Einblicke')}</h2>
      <p>{t('Our research explained, with real simulations behind every figure.', 'Unsere Forschung verständlich erklärt, mit echten Simulationen hinter jeder Abbildung.')}</p></div>
    {insights()}
    <p class="more"><a href="/blog/">{t('All articles', 'Alle Artikel')} →</a></p>
  </div>
</section>
{contact_section()}
</main>'''
    # old anchors of the home page lead to their new place
    redirects = '''<script>
/* Old links to sections of the former home page go to their new pages. */
(function(){var m={'#leistungen':'/services/','#ansatz':'/services/#approach','#zielgruppen':'/services/#who','#ablauf':'/services/#process','#werkzeuge':'/products/','#ueber':'/company/#founder','#publikationen':'/research/#publications','#wissen':'/blog/'};
var to=m[location.hash]; if(to) location.replace(to);
var q=new URLSearchParams(location.search).get('topic'); if(q){var r=document.querySelector('input[name=topic][value="'+q.replace(/[^a-z]/g,'')+'"]'); if(r){r.checked=true; r.dispatchEvent(new Event('change',{bubbles:true}));}}})();
</script>'''
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "Deep Quantum Science", "url": BASE + "/",
           "logo": BASE + "/assets/logo.webp", "email": "deepqscience@gmail.com",
           "address": {"@type": "PostalAddress", "addressLocality": "Regensburg", "addressCountry": "DE"},
           "sameAs": ["https://www.linkedin.com/in/maseim-bassis-kenmoe-22077", "https://www.youtube.com/@DeepQuantumScience"]}
    write('/', 'Deep Quantum Science · From fundamental physics to advanced technology',
          'Research-driven Deep Tech from Regensburg, Germany: verified scientific computing, quantum simulation and control, and scientific software.',
          body + '\n' + redirects, org)


def technologies():
    rel = {
        'verified': ('DeepQ Math Debugger', t('Concept &amp; R&amp;D', 'Konzept &amp; F&amp;E')),
        'compiler': ('DeepQ Physics Compiler', t('Planned research project', 'Geplantes Forschungsprojekt')),
        'quantum-control': ('DeepQ Quantum Studio', t('Planned research project', 'Geplantes Forschungsprojekt')),
        'discovery': ('DeepQ Discovery Engine', t('Long-term research initiative', 'Langfristige Forschungsinitiative')),
    }
    blocks = []
    for k, en, de, den, dde in AXES:
        works = [w for w in WORKS if w[6] == k]
        wl = ''.join(f'<li>{(f"<a href={chr(34)}{w[1]}{chr(34)} target={chr(34)}_blank{chr(34)} rel={chr(34)}noopener{chr(34)}>{w[0]} ↗</a>" if w[1] else w[0])} <small>{w[2]}</small></li>' for w in works)
        side = ''
        if works:
            side += f'<div><h3>{t("Related publications", "Zugehörige Publikationen")}</h3><ul class="plain">{wl}</ul></div>'
        if k in rel:
            side += f'<div><h3>{t("Related project", "Zugehöriges Projekt")}</h3><p><b>{rel[k][0]}</b> · {rel[k][1]}</p><p><a href="/products/">{t("See all projects", "Alle Projekte ansehen")} →</a></p></div>'
        if not side:
            side = f'<div><p class="muted">{t("Exploratory area: we welcome collaborations to shape it.", "Explorativer Bereich: Wir freuen uns über Kooperationen, um ihn zu gestalten.")}</p><p><a href="/?topic=partnership#kontakt">{COLLAB} →</a></p></div>'
        blocks.append(f'<section class="axis-row" id="{k}"><div><p class="axis-kind">{AREA}</p><h2>{t(en, de)}</h2><p class="lead">{t(den, dde)}</p></div><div class="axis-side">{side}</div></section>')
    body = page_head(t('Technologies', 'Technologien'), t('Our Technologies', 'Unsere Technologien'),
                     t('From Fundamental Research to Real-World Technology. Six strategic R&amp;D areas, built on our own research.',
                       'Von der Grundlagenforschung zur praktischen Technologie. Sechs strategische F&amp;E-Bereiche auf Grundlage unserer eigenen Forschung.'), visual='mark3d')
    body += '<main><div class="wrap">' + ''.join(blocks) + f'''
  <div class="endcta"><a class="btn btn-primary" href="/?topic=partnership#kontakt">{COLLAB}<span class="arr" aria-hidden="true">→</span></a><a class="btn btn-ghost" href="/research/">{t('Our research', 'Unsere Forschung')}</a></div>
</div></main>'''
    write('/technologies/', 'Technologies · Deep Quantum Science',
          'Six strategic R&amp;D areas: verified scientific computing, physics compiler, quantum simulation and control, quantum sensing, automated discovery, virtual laboratories.', body)


def products():
    av, fu = product_cards('h2')
    body = page_head(t('Products', 'Produkte'), t('Products and projects', 'Produkte und Projekte'),
                     t('What you can use today, and what we are researching. Future projects are not for sale and have no release date.',
                       'Was Sie heute nutzen können und woran wir forschen. Zukünftige Projekte sind nicht käuflich und haben keinen Veröffentlichungstermin.'), visual='key')
    body += f'''<main><div class="wrap">
  <section class="pgroup"><h2 class="sub">{t('Available', 'Verfügbar')}</h2><div class="prodgrid">{av}</div>
    <p class="note">{t('DeepQ Manuscript documentation: <a href="/blog/how-deepq-manuscript-works">how the converter is designed</a>. Licences for groups and institutes on request.',
                       'Dokumentation zu DeepQ Manuscript: <a href="/blog/how-deepq-manuscript-works">wie der Konverter aufgebaut ist</a>. Lizenzen für Gruppen und Institute auf Anfrage.')}</p></section>
  <section class="pgroup"><h2 class="sub">{t('Research projects', 'Forschungsprojekte')}</h2><div class="prodgrid four">{fu}</div></section>
</div></main>'''
    write('/products/', 'Products · Deep Quantum Science',
          'DeepQ Manuscript and Paper2Talk, available today; the arXiv digest, free; and the research projects DeepQ Math Debugger, Physics Compiler, Quantum Studio and Discovery Engine.', body)


def research():
    pubs = section(SRC, 'publikationen')
    pubs = pubs.replace('id="publikationen"', 'id="publications"')
    pubs = re.sub(r'<p class="label">.*?</p>', '<p class="label">' + t('Publications', 'Publikationen') + '</p>', pubs, count=1, flags=re.S)
    pubs = re.sub(r'<h2>.*?</h2>', '<h2>' + t('Academic work of the founder', 'Akademische Arbeiten des Gründers') + '</h2>', pubs, count=1, flags=re.S)
    pubs = pubs.replace('<div class="pub-more"><button type="button" class="btn btn-ghost" id="pubs-all" hidden>', '<div class="pub-more"><button type="button" class="btn btn-ghost" id="pubs-all-off" hidden>')
    lab = [
        ('Research Insights', 'Forschungseinblicke', 'Scientific results explained.', 'Wissenschaftliche Ergebnisse verständlich erklärt.',
         ['quantum-spins-are-binary-numbers', 'from-bits-to-trits-spin-1', 'perturbation-theory-matrix-machine', 'perturbation-theory-explained']),
        ('Computational Experiments', 'Rechenexperimente', 'Reproducible simulations.', 'Reproduzierbare Simulationen.',
         ['ising-chain-pfaffians', 'haldane-chain', 'many-body-localization']),
        ('Technology Development', 'Technologieentwicklung', 'Architecture and algorithms.', 'Architektur und Algorithmen.',
         ['how-deepq-manuscript-works']),
        ('Technical Benchmarks', 'Technische Benchmarks', 'Comparisons and validation.', 'Vergleiche und Validierung.', []),
    ]
    titles = {h: (en, de) for h, _, _, _, en, de in re.findall(r'<a class="card" href="([^"]+)"><img[^>]*src="([^"]+)"[^>]*>.*?<time datetime="([^"]+)">([^<]+)</time>.*?<span class="en">([^<]+)</span><span class="de">([^<]+)</span>', BLOG, re.S)}
    labhtml = ''
    for en, de, den, dde, posts in lab:
        items = ''.join(f'<li><a href="/blog/{p}">{t(*titles[p])}</a></li>' for p in posts if p in titles)
        if not items:
            items = '<li class="muted">' + t('First benchmark in preparation (see above).', 'Erster Benchmark in Vorbereitung (siehe oben).') + '</li>'
        labhtml += f'<article><h3>{t(en, de)}</h3><p>{t(den, dde)}</p><ul class="plain">{items}</ul></article>'
    body = page_head(t('Research', 'Forschung'), t('Our Scientific Foundations', 'Unsere wissenschaftlichen Grundlagen'),
                     t('From fundamental research to mathematical algorithms, computational technology and industrial applications.',
                       'Von der Grundlagenforschung über mathematische Algorithmen und Rechentechnologien zu industriellen Anwendungen.'))
    body += f'''<main>
<section class="block" id="foundations"><div class="wrap">
  <div class="sec-head"><h2>{t('Scientific foundations', 'Wissenschaftliche Grundlagen')}</h2>
    <p>{t('Selected works of the founder and the technology each one could lead to. These are academic results with co-authors; company results will be shown separately once they exist.',
          'Ausgewählte Arbeiten des Gründers und die Technologie, zu der sie jeweils führen könnten. Es handelt sich um akademische Ergebnisse mit Koautoren; Ergebnisse des Unternehmens werden gesondert gezeigt, sobald es sie gibt.')}</p></div>
  {works_table()}
</div></section>
{absolutize(pubs)}
<section class="block" id="benchmarks"><div class="wrap">
  <div class="sec-head"><h2>{t('Benchmarks', 'Benchmarks')}</h2>
    <p>{t('A place for reproducible comparisons. Each benchmark will state computing time, memory, accuracy, tool versions, hardware, code and data.',
          'Ein Ort für reproduzierbare Vergleiche. Jeder Benchmark nennt Rechenzeit, Speicher, Genauigkeit, Werkzeugversionen, Hardware, Code und Daten.')}</p></div>
  <div class="bench"><p class="status st-rd">{t('In preparation · no result published yet', 'In Vorbereitung · noch kein Ergebnis veröffentlicht')}</p>
    <h3>{t('Building spin operators: Dirac representation versus the traditional method', 'Aufbau von Spinoperatoren: Dirac-Darstellung im Vergleich zur klassischen Methode')}</h3>
    <p>{t('First candidate, based on <a href="https://doi.org/10.1016/j.physb.2026.419578" target="_blank" rel="noopener">Dirac representation for lattice spin operators</a>. Results will be published here only after measurement, with everything needed to reproduce them.',
          'Erster Kandidat, auf Grundlage von <a href="https://doi.org/10.1016/j.physb.2026.419578" target="_blank" rel="noopener">Dirac representation for lattice spin operators</a>. Ergebnisse erscheinen hier erst nach der Messung, mit allem, was zur Reproduktion nötig ist.')}</p></div>
</div></section>
<section class="block" id="lab"><div class="wrap">
  <div class="sec-head"><h2>DeepQ Research Lab</h2>
    <p>{t('Our articles, sorted by what they show.', 'Unsere Artikel, geordnet nach dem, was sie zeigen.')}</p></div>
  <div class="lab">{labhtml}</div>
  <p class="more"><a href="/blog/">{t('All articles', 'Alle Artikel')} →</a></p>
</div></section>
</main>'''
    write('/research/', 'Research · Deep Quantum Science',
          'Scientific foundations of Deep Quantum Science: publications on Landau–Zener physics, spin representations and eigenvalue algorithms, benchmarks and the DeepQ Research Lab.', body)


def services():
    keep = []
    for sid, new in (('leistungen', 'consulting'), ('ansatz', 'approach'), ('zielgruppen', 'who'), ('ablauf', 'process')):
        keep.append(absolutize(section(SRC, sid).replace(f'id="{sid}"', f'id="{new}"')).replace('href="#kontakt"', 'href="/#kontakt"'))
    # the former "In-house tools" section: its DeepQ Manuscript card now lives on /products/, the examples stay here
    tools = re.sub(r'<article class="tool-feature">.*?</article>\s*', '', OLD_TOOLS, count=1, flags=re.S)
    tools = re.sub(r'<p class="label">.*?</p>', '<p class="label">' + t('Tools', 'Werkzeuge') + '</p>', tools, count=1, flags=re.S)
    tools = re.sub(r'<h2[^>]*>.*?</h2>', '<h2>' + t('Research tools we build with our clients.', 'Forschungswerkzeuge, die wir mit unseren Kunden entwickeln.') + '</h2>', tools, count=1, flags=re.S)
    tools = absolutize(tools.replace('id="werkzeuge"', 'id="tools"').replace(' grid-bg', ''))
    tools = tools.replace('<h4>', '<h3>').replace('</h4>', '</h3>')  # the tool cards sit right under the section's h2
    body = page_head(t('Services', 'Dienstleistungen'), t('Services', 'Dienstleistungen'),
                     t('Scientific consulting, custom scientific software, AI and data science, and training.',
                       'Wissenschaftliche Beratung, individuelle wissenschaftliche Software, KI und Data Science sowie Schulungen.'))
    body += f'''<main>
<section class="block"><div class="wrap">{services4('h2')}
  <div class="cta-row"><a class="btn btn-primary" href="/#kontakt">{BOOK}<span class="arr" aria-hidden="true">→</span></a></div></div></section>
{''.join(keep)}
{tools}
<section class="block"><div class="wrap endcta"><a class="btn btn-primary" href="/#kontakt">{BOOK}<span class="arr" aria-hidden="true">→</span></a></div></section>
</main>'''
    write('/services/', 'Services · Deep Quantum Science',
          'Scientific consulting, custom scientific software, AI and data science, and training from Regensburg, Germany. Free first consultation.', body)


def company():
    about = section(SRC, 'ueber').replace('id="ueber"', 'id="founder"')
    about = re.sub(r'<p class="label">.*?</p>', '<p class="label">' + t('Founder', 'Gründer') + '</p>', about, count=1, flags=re.S)
    # the founder's name, as the site already states it in this section
    about = re.sub(r'<h2 style="margin-top:18px">.*?</h2>', '<h2 style="margin-top:18px">Dr. Maseim Bassis Kenmoe</h2>', about, count=1, flags=re.S)
    about = about.replace('</dl>', '</dl>\n      <p class="links-row"><a href="/research/#publications">' + t('Publications', 'Publikationen') + '</a> · '
                          '<a href="https://scholar.google.com/citations?user=" data-scholar>Google Scholar</a> · <a href="https://www.linkedin.com/in/maseim-bassis-kenmoe-22077" target="_blank" rel="noopener">LinkedIn</a></p>', 1)
    scholar = re.search(r'href="(https://scholar\.google\.com[^"]*)"', SRC)
    about = about.replace('href="https://scholar.google.com/citations?user=" data-scholar', f'href="{scholar.group(1)}" target="_blank" rel="noopener"' if scholar else 'href="/research/#publications"')
    mission_en = ('Deep Quantum Science is a research-driven technology venture dedicated to transforming fundamental scientific knowledge into advanced computational technologies. '
                  'Our mission is to develop reliable, transparent and reproducible solutions that empower researchers, engineers and industrial innovators to solve complex scientific and technological challenges. '
                  'By combining theoretical physics, applied mathematics, scientific computing and quantum technologies, we aim to bridge the gap between fundamental research and real-world applications.')
    mission_de = ('Deep Quantum Science ist ein forschungsorientiertes Technologieunternehmen, das wissenschaftliche Grundlagen in fortschrittliche Rechentechnologien überführen möchte. '
                  'Unsere Mission ist die Entwicklung zuverlässiger, transparenter und reproduzierbarer Lösungen für komplexe wissenschaftliche und technologische Herausforderungen. '
                  'Durch die Verbindung von theoretischer Physik, angewandter Mathematik, wissenschaftlichem Rechnen und Quantentechnologien wollen wir Grundlagenforschung und praktische Anwendungen zusammenführen.')
    body = page_head(t('Company', 'Unternehmen'), t('Our Mission', 'Unsere Mission'), t(mission_en, mission_de))
    body += f'''<main>
{absolutize(about)}
<section class="block" id="partnerships"><div class="wrap">
  <div class="sec-head"><h2>{t('Partnerships', 'Partnerschaften')}</h2>
    <p>{t('We welcome collaborations with universities, research institutions and industrial partners interested in joint research, computational technology and pilot projects.',
          'Wir freuen uns über Kooperationen mit Hochschulen, Forschungseinrichtungen und Industriepartnern, die an gemeinsamer Forschung, Rechentechnologien und Pilotprojekten interessiert sind.')}</p></div>
  <div class="cta-row"><a class="btn btn-primary" href="/?topic=partnership#kontakt">{COLLAB}<span class="arr" aria-hidden="true">→</span></a><a class="btn btn-ghost" href="/investors/">{t('For investors', 'Für Investoren')}</a></div>
</div></section>
<section class="block" id="roadmap"><div class="wrap">
  <div class="sec-head"><h2>{t('Technology Roadmap', 'Technologie-Roadmap')}</h2></div>
  {roadmap()}
</div></section>
</main>'''
    write('/company/', 'Company · Deep Quantum Science',
          'Deep Quantum Science, a research-driven technology venture in Regensburg, Germany: mission, founder, partnerships and technology roadmap.', body)


def investors():
    P = [
        ('Deep Quantum Science is a research-driven Deep Tech venture based in Regensburg, Germany.',
         'Deep Quantum Science ist ein forschungsorientiertes Deep-Tech-Unternehmen mit Sitz in Regensburg, Deutschland.'),
        ('Our vision is to transform advances in theoretical physics, mathematics and scientific computing into scalable computational technologies.',
         'Unsere Vision ist es, Fortschritte in der theoretischen Physik, Mathematik und im wissenschaftlichen Rechnen in skalierbare Rechentechnologien zu überführen.'),
        ('We are exploring technological opportunities across verified scientific computing, quantum simulation and control, quantum sensing, automated scientific discovery and advanced numerical modelling.',
         'Wir untersuchen technologische Möglichkeiten im verifizierbaren wissenschaftlichen Rechnen, in Quantensimulation und Quantenkontrolle, Quantensensorik, automatisierter wissenschaftlicher Entdeckung und fortgeschrittener numerischer Modellierung.'),
        ('Our approach combines scientific expertise, mathematical rigour, algorithmic innovation and reproducible software development.',
         'Unser Ansatz verbindet wissenschaftliche Expertise, mathematische Strenge, algorithmische Innovation und reproduzierbare Softwareentwicklung.'),
    ]
    Q = [
        ('We welcome discussions with venture capital investors, research institutions, technology companies and strategic partners interested in supporting the development of next-generation scientific technologies.',
         'Wir freuen uns über Gespräche mit Venture-Capital-Investoren, Forschungseinrichtungen, Technologieunternehmen und strategischen Partnern.'),
        ('We are particularly interested in early-stage Deep Tech funding, collaborative research and industrial pilot projects.',
         'Unser besonderes Interesse gilt der Frühphasenfinanzierung im Deep-Tech-Bereich, gemeinsamer Forschung und industriellen Pilotprojekten.'),
    ]
    body = page_head(t('Investors', 'Investoren'), t('Investing in the Future of Scientific Computing', 'Investieren in die Zukunft des wissenschaftlichen Rechnens'), t(*P[0]))
    body += f'''<main><div class="wrap prose">
  {''.join(f'<p>{t(en, de)}</p>' for en, de in P[1:])}
  <h2>{t('Investment &amp; Strategic Partnerships', 'Investitionen &amp; strategische Partnerschaften')}</h2>
  {''.join(f'<p>{t(en, de)}</p>' for en, de in Q)}
  <p class="big">{t('Let’s build the future of scientific discovery together.', 'Gestalten wir gemeinsam die Zukunft wissenschaftlicher Entdeckungen.')}</p>
  <p>{t('Contact Deep Quantum Science for a confidential discussion.', 'Kontaktieren Sie Deep Quantum Science für ein vertrauliches Gespräch.')}</p>
  <div class="cta-row"><a class="btn btn-primary" href="/?topic=partnership#kontakt">{t('Request a confidential discussion', 'Vertrauliches Gespräch anfragen')}<span class="arr" aria-hidden="true">→</span></a>
    <a class="btn btn-ghost" href="/technologies/">{t('Our technologies', 'Unsere Technologien')}</a></div>
</div></main>'''
    write('/investors/', 'Investors · Deep Quantum Science',
          'Deep Quantum Science, a research-driven Deep Tech venture in Regensburg, Germany, welcomes discussions with investors and strategic partners.', body)


if __name__ == '__main__':
    home(); technologies(); products(); research(); services(); company(); investors()
