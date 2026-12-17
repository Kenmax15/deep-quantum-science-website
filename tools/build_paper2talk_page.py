"""Generates site/paper2talk.html, the Paper2Talk product and sales page.

It reuses the head and styles of site/manuscript.html (fonts, colours, nav, consent, favicons), so the
two product pages always look alike. Download links are filled in by the page itself from
site/paper2talk/latest.json, the same file the installed program reads for its updates.

    python tools/build_paper2talk_page.py
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'site'
src = (SITE / 'manuscript.html').read_text(encoding='utf-8')
head = src[:src.index('</head>')]

DESC = ('Paper2Talk turns a scientific paper (PDF) into a calm video conversation between two presenters, '
        'checked sentence by sentence against the paper. Windows and Linux. Free trial, licence 29.99 EUR.')
head = head.replace('<title>DeepQ Manuscript · Deep Quantum Science</title>', '<title>Paper2Talk · Deep Quantum Science</title>')
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{DESC}">', head)
for a, b in [('https://deep-quantum-science.com/manuscript"', 'https://deep-quantum-science.com/paper2talk"'),
             ('content="DeepQ Manuscript"', 'content="Paper2Talk"'),
             ('/assets/og/manuscript.jpg', '/assets/og/paper2talk.jpg')]:
    assert a in head, a
    head = head.replace(a, b)

EXTRA_CSS = """<style id="p2t">
.counter b.inf{font-size:calc(var(--step-4) * .9)}
.video{margin:40px 0 0;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,4fr);gap:clamp(24px,4vw,48px);align-items:center}
.video img{display:block;width:100%;height:auto;border-radius:18px;border:1px solid var(--rule)}
.video figcaption{display:grid;gap:12px;color:var(--text-2);font-size:15px}
.video figcaption b{color:var(--text);font:500 var(--step-2)/1.15 var(--display)}
.dls{display:grid;gap:16px;margin-top:36px}
.dls .dl{margin-top:0}
.dl .os{font:500 12px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--mint)}
.dl-hint code{font:500 13px var(--mono);color:var(--text)}
@media(max-width:900px){.video{grid-template-columns:1fr}}
</style>
"""

EN_DE = lambda en, de: f'<span class="en">{en}</span><span class="de">{de}</span>'

BODY = f"""</head>
<body>
<nav class="nav" aria-label="Main navigation">
  <div class="wrap">
    <a class="brand" href="./" aria-label="Deep Quantum Science">
      <img src="assets/logo-nav.webp" alt="" width="34" height="37">
      <span>Deep Quantum Science<small>Consulting · Regensburg</small></span>
    </a>
    <div class="links" id="nav-links">
      <a href="#features">{EN_DE('Features', 'Funktionen')}</a>
      <a href="#download">{EN_DE('Free trial', 'Testversion')}</a>
      <a href="#requirements">{EN_DE('Requirements', 'Voraussetzungen')}</a>
      <a href="#help">{EN_DE('Help', 'Hilfe')}</a>
      <a href="./">{EN_DE('Main site', 'Zur Startseite')}</a>
      <button type="button" class="links-theme" id="theme-toggle-2">{EN_DE('Light / dark mode', 'Hell / Dunkel')}</button>
      <a href="#download" class="links-contact">{EN_DE('Free trial', 'Kostenlos testen')}</a>
    </div>
    <div class="nav-actions">
      <button type="button" class="theme-btn" id="theme-toggle" aria-label="Switch light/dark mode" title="Light / dark mode">
        <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>
        <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      </button>
      <div class="lang" role="group" aria-label="Language / Sprache">
        <button type="button" id="lang-en" data-lang="en" aria-pressed="true">EN</button>
        <button type="button" id="lang-de" data-lang="de" aria-pressed="false">DE</button>
      </div>
      <a class="btn btn-primary" href="#download">{EN_DE('Free trial', 'Kostenlos testen')}</a>
      <button type="button" class="menu-btn" id="menu-toggle" data-menu="auto" aria-expanded="false" aria-controls="nav-links"><span class="sr">{EN_DE('Menu', 'Menü')}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path class="l1" d="M4 7h16"/><path class="l2" d="M4 12h16"/><path class="l3" d="M4 17h16"/></svg>
      </button>
    </div>
  </div>
</nav>

<header class="p-hero" id="top">
  <div class="wrap">
    <div>
      <p class="label">{EN_DE('Software · Windows &amp; Linux', 'Software · Windows &amp; Linux')}</p>
      <h1 style="margin-top:18px">Paper<em class="mint">2</em>Talk</h1>
      <p class="lead">{EN_DE('Your paper, explained as a conversation. Two presenters talk it through in a calm video, and every sentence they say is checked against the paper.',
                             'Ihr Artikel als Gespräch erklärt. Zwei Moderatoren besprechen ihn in einem ruhigen Video, und jeder ihrer Sätze wird am Artikel überprüft.')}</p>
      <div class="price-line"><b>29,99&nbsp;€</b><span>{EN_DE('one-time · per user · no subscription', 'einmalig · pro Nutzer · kein Abo')}</span></div>
      <div class="cta-row">
        <a class="btn btn-primary" href="#download">{EN_DE('Download free trial', 'Kostenlos testen')}<span class="arr" aria-hidden="true">↓</span></a>
        <a class="btn btn-ghost" href="#buy">{EN_DE('Buy licence', 'Lizenz kaufen')}</a>
      </div>
      <p class="fine"><span class="p2t-version">{EN_DE('Windows 10/11 and Linux (64-bit)', 'Windows 10/11 und Linux (64 Bit)')}</span> · {EN_DE('5 free videos · videos in English or French', '5 kostenlose Videos · Videos auf Englisch oder Französisch')}</p>
    </div>
    <figure class="shot"><img fetchpriority="high" width="1400" height="1138" srcset="assets/paper2talk-app-800.webp 800w, assets/paper2talk-app.webp 1400w" sizes="(max-width: 860px) 92vw, 560px" src="assets/paper2talk-app.webp" alt="Paper2Talk window: seven steps from Article to Production, with the script of a dialogue between two presenters"></figure>
  </div>
</header>

<main>
<section class="block" id="features">
  <div class="wrap">
    <div style="display:grid;gap:18px;max-width:760px">
      <p class="label">{EN_DE('From PDF to episode', 'Vom PDF zur Folge')}</p>
      <h2 style="font-size:var(--step-3)">{EN_DE('Drop a paper. Get a conversation.', 'Artikel ablegen. Gespräch erhalten.')}</h2>
    </div>
    <figure class="video">
      <img loading="lazy" width="960" height="540" srcset="assets/paper2talk-video-800.webp 800w, assets/paper2talk-video.webp 960w" sizes="(max-width: 900px) 92vw, 640px" src="assets/paper2talk-video.webp" alt="A frame of a Paper2Talk video: the paper's title and first page, the two presenters, and the subtitle of the presenter who is speaking">
      <figcaption>
        <b>{EN_DE('A calm episode, not a slideshow.', 'Eine ruhige Folge, keine Diashow.')}</b>
        <span>{EN_DE('Two presenters take turns. The paper, its authors and its figures appear as they are discussed, and the subtitles come in word by word.',
                     'Zwei Moderatoren wechseln sich ab. Der Artikel, seine Autoren und seine Abbildungen erscheinen, wenn darüber gesprochen wird, und die Untertitel erscheinen Wort für Wort.')}</span>
      </figcaption>
    </figure>
    <div class="dirs">
      <article class="dir w"><span class="badge2">{EN_DE('7 STEPS', '7 SCHRITTE')}</span><h3>{EN_DE('You stay in charge', 'Sie behalten die Kontrolle')}</h3><ul>
        <li>{EN_DE('Paper2Talk reads the PDF, finds the authors, figures and key results', 'Paper2Talk liest das PDF und findet Autoren, Abbildungen und Kernergebnisse')}</li>
        <li>{EN_DE('It writes the dialogue; you can edit every line, or paste a script from your own AI', 'Es schreibt den Dialog; Sie können jede Zeile ändern oder ein Skript aus Ihrer eigenen KI einfügen')}</li>
        <li>{EN_DE('Verification checks each sentence against the passage of the paper that supports it', 'Die Prüfung vergleicht jeden Satz mit der Textstelle des Artikels, die ihn belegt')}</li>
        <li>{EN_DE('Choose the figures, the presenters, their voices, the colours and the music', 'Wählen Sie Abbildungen, Moderatoren, Stimmen, Farben und Musik')}</li>
        <li>{EN_DE('A progress bar shows how long the production will take', 'Ein Fortschrittsbalken zeigt, wie lange die Produktion dauert')}</li>
      </ul></article>
      <article class="dir t"><span class="badge2">{EN_DE('ONE SCRIPT, MANY FORMATS', 'EIN SKRIPT, VIELE FORMATE')}</span><h3>{EN_DE('What you get', 'Was Sie erhalten')}</h3><ul>
        <li>{EN_DE('The full video (MP4) and a 2-minute summary', 'Das vollständige Video (MP4) und eine Zusammenfassung in 2 Minuten')}</li>
        <li>{EN_DE('Audio only (MP3) with subtitles, and a transcript', 'Nur Audio (MP3) mit Untertiteln, und ein Transkript')}</li>
        <li>{EN_DE('Seminar slides (PowerPoint) with the dialogue in the speaker notes', 'Seminarfolien (PowerPoint) mit dem Dialog in den Sprechernotizen')}</li>
        <li>{EN_DE('A journal club sheet: questions, methods, results and limits', 'Ein Journal-Club-Blatt: Fragestellung, Methoden, Ergebnisse und Grenzen')}</li>
        <li>{EN_DE('A literature review from a Zotero collection, DOIs or arXiv links', 'Eine Literaturübersicht aus einer Zotero-Sammlung, DOIs oder arXiv-Links')}</li>
      </ul></article>
    </div>
    <div class="feat">
      <div><b>{EN_DE('Runs on your computer', 'Läuft auf Ihrem Rechner')}</b><p>{EN_DE('In the free mode the script, the voices and the video are all made locally. Your paper is not uploaded.', 'Im kostenlosen Modus entstehen Skript, Stimmen und Video lokal. Ihr Artikel wird nicht hochgeladen.')}</p></div>
      <div><b>{EN_DE('Better scripts if you want', 'Bessere Skripte, wenn Sie möchten')}</b><p>{EN_DE('With your own Claude API key, Paper2Talk writes richer scripts for about 1 cent to 0.55 $ per paper, paid to the provider.', 'Mit Ihrem eigenen Claude-API-Schlüssel schreibt Paper2Talk ausführlichere Skripte für etwa 1 Cent bis 0,55 $ pro Artikel, bezahlt an den Anbieter.')}</p></div>
      <div><b>{EN_DE('For seminars and journal clubs', 'Für Seminare und Journal Clubs')}</b><p>{EN_DE('Present a paper, yours or a colleague’s, in a few minutes.', 'Stellen Sie einen Artikel, Ihren eigenen oder einen fremden, in wenigen Minuten vor.')}</p></div>
      <div><b>{EN_DE('Every claim has a source', 'Jede Aussage hat eine Quelle')}</b><p>{EN_DE('Each sentence points to the passage of the paper that supports it, with the page highlighted.', 'Jeder Satz verweist auf die belegende Textstelle, mit hervorgehobener Seite.')}</p></div>
      <div><b>{EN_DE('Episodes are kept', 'Folgen bleiben erhalten')}</b><p>{EN_DE('Every episode is saved in your Documents folder and can be reopened and changed later.', 'Jede Folge wird in Ihrem Dokumente-Ordner gespeichert und kann später wieder geöffnet und geändert werden.')}</p></div>
      <div><b>{EN_DE('Offline activation', 'Offline-Aktivierung')}</b><p>{EN_DE('Enter your licence key once. No account and no internet connection needed.', 'Lizenzschlüssel einmal eingeben. Kein Konto und keine Internetverbindung nötig.')}</p></div>
    </div>
  </div>
</section>

<section class="block grid-bg" id="download">
  <div class="wrap">
    <div style="display:grid;gap:18px;max-width:760px">
      <p class="label">{EN_DE('Free trial', 'Kostenlose Testversion')}</p>
      <h2 style="font-size:var(--step-3)">{EN_DE('Try it on your own papers.', 'Testen Sie mit Ihren eigenen Artikeln.')}</h2>
    </div>
    <div class="trial-grid">
      <div class="counter">
        <div><b>5</b><span>{EN_DE('videos', 'Videos')}</span></div>
        <div><b class="inf">∞</b><span>{EN_DE('scripts, audio, transcripts and slides', 'Skripte, Audio, Transkripte und Folien')}</span></div>
      </div>
      <ul class="rules">
        <li>{EN_DE('The trial is the full program. Every feature works; only the number of videos is limited to 5.', 'Die Testversion ist das vollständige Programm. Alle Funktionen sind enthalten; nur die Zahl der Videos ist auf 5 begrenzt.')}</li>
        <li>{EN_DE('No expiry date and no registration. Videos you already made stay yours.', 'Kein Ablaufdatum und keine Registrierung. Bereits erstellte Videos bleiben Ihre.')}</li>
        <li>{EN_DE('When you buy a licence, you enter the key in the same program. No reinstall needed.', 'Nach dem Kauf geben Sie den Schlüssel im selben Programm ein. Keine Neuinstallation nötig.')}</li>
      </ul>
    </div>
    <div class="dls">
      <div class="dl" id="dl-windows">
        <div class="meta">
          <span class="os">Windows 10 / 11</span>
          <b class="file">{EN_DE('Paper2Talk for Windows', 'Paper2Talk für Windows')}</b>
          <span class="info"></span>
          <span class="sha"></span>
        </div>
        <a class="btn btn-primary" href="https://github.com/Kenmax15/paper2talk/releases/latest">{EN_DE('Download', 'Herunterladen')}<span class="arr" aria-hidden="true">↓</span></a>
        <p class="dl-hint"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5l-8-3Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 8v5M12 16.5v.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span class="how-exe" hidden>{EN_DE('Run the installer. No administrator rights are needed. The installer is not yet digitally signed, so Windows may show a warning; compare the SHA-256 checksum to make sure the file is authentic.', 'Starten Sie das Installationsprogramm. Administratorrechte sind nicht nötig. Das Installationsprogramm ist noch nicht digital signiert, daher kann Windows eine Warnung anzeigen; vergleichen Sie die SHA-256-Prüfsumme, um sicherzugehen, dass die Datei echt ist.')}</span><span class="how-zip">{EN_DE('Unzip the file, then double-click <code>install.cmd</code>. No administrator rights are needed. The installer is not yet digitally signed, so Windows may show a warning; compare the SHA-256 checksum to make sure the file is authentic.', 'Entpacken Sie die Datei und doppelklicken Sie auf <code>install.cmd</code>. Administratorrechte sind nicht nötig. Das Installationsprogramm ist noch nicht digital signiert, daher kann Windows eine Warnung anzeigen; vergleichen Sie die SHA-256-Prüfsumme, um sicherzugehen, dass die Datei echt ist.')}</span></p>
      </div>
      <div class="dl" id="dl-linux">
        <div class="meta">
          <span class="os">Linux · x86-64</span>
          <b class="file">{EN_DE('Paper2Talk for Linux', 'Paper2Talk für Linux')}</b>
          <span class="info"></span>
          <span class="sha"></span>
        </div>
        <a class="btn btn-primary" href="https://github.com/Kenmax15/paper2talk/releases/latest">{EN_DE('Download', 'Herunterladen')}<span class="arr" aria-hidden="true">↓</span></a>
        <p class="dl-hint"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 17l6-6-6-6M12 19h8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg><span>{EN_DE('Unpack the archive and run <code>./install.sh</code>. Paper2Talk then appears in your applications menu and as the command <code>paper2talk</code>.', 'Entpacken Sie das Archiv und starten Sie <code>./install.sh</code>. Paper2Talk erscheint dann im Anwendungsmenü und als Befehl <code>paper2talk</code>.')}</span></p>
      </div>
    </div>
    <p class="note">{EN_DE('<b>First start.</b> The download is small. On first start, Paper2Talk fetches its engine once (Python, PyTorch and the voices, about 1 GB, 5 to 15 minutes). After that it updates itself when a new version is out, and checks each update file before installing it.',
                            '<b>Erster Start.</b> Der Download ist klein. Beim ersten Start lädt Paper2Talk einmalig seine Laufzeitumgebung (Python, PyTorch und die Stimmen, etwa 1 GB, 5 bis 15 Minuten). Danach aktualisiert es sich selbst, wenn eine neue Version erscheint, und prüft jede Update-Datei vor der Installation.')}</p>
  </div>
</section>

<section class="block" id="requirements">
  <div class="wrap">
    <div style="display:grid;gap:18px;max-width:760px">
      <p class="label">{EN_DE('Requirements', 'Voraussetzungen')}</p>
      <h2 style="font-size:var(--step-3)">{EN_DE('What you need.', 'Was Sie brauchen.')}</h2>
    </div>
    <table class="spec">
      <tr><th>{EN_DE('System', 'System')}</th><td>{EN_DE('Windows 10 or 11 (64-bit), or a 64-bit Linux desktop (x86-64)', 'Windows 10 oder 11 (64 Bit) oder ein 64-Bit-Linux-Desktop (x86-64)')}</td></tr>
      <tr><th>{EN_DE('Memory and disk', 'Speicher')}</th><td>{EN_DE('8 GB of RAM recommended. About 2 GB of disk for the program, plus a few GB if you use the free script writer.', '8 GB Arbeitsspeicher empfohlen. Etwa 2 GB Festplatte für das Programm, dazu einige GB, wenn Sie den kostenlosen Skriptautor nutzen.')}</td></tr>
      <tr><th>{EN_DE('Graphics card', 'Grafikkarte')}</th><td>{EN_DE('Not needed. Animated faces are slower without one; still portraits work on any computer.', 'Nicht nötig. Animierte Gesichter sind ohne Grafikkarte langsamer; Standbilder funktionieren auf jedem Rechner.')}</td></tr>
      <tr><th>Internet</th><td>{EN_DE('Once at first start, and once to set up the free script writer. Paid writers and online voices need a connection and your own account.', 'Einmal beim ersten Start und einmal zur Einrichtung des kostenlosen Skriptautors. Kostenpflichtige Autoren und Online-Stimmen brauchen eine Verbindung und Ihr eigenes Konto.')}</td></tr>
      <tr><th>{EN_DE('Input', 'Eingabe')}</th><td>{EN_DE('A scientific article as a PDF with selectable text (arXiv and journal PDFs work best)', 'Ein wissenschaftlicher Artikel als PDF mit markierbarem Text (am besten arXiv- und Zeitschriften-PDFs)')}</td></tr>
      <tr><th>{EN_DE('Languages', 'Sprachen')}</th><td>{EN_DE('Videos in English or French. The program itself is in English.', 'Videos auf Englisch oder Französisch. Das Programm selbst ist auf Englisch.')}</td></tr>
      <tr><th>{EN_DE('Not supported', 'Nicht unterstützt')}</th><td>{EN_DE('macOS, and scanned PDFs without a text layer', 'macOS sowie gescannte PDFs ohne Textebene')}</td></tr>
    </table>
  </div>
</section>

<section class="block grid-bg" id="buy">
  <div class="wrap buy">
    <div style="display:grid;gap:22px">
      <p class="label">{EN_DE('Licence', 'Lizenz')}</p>
      <h2 style="font-size:var(--step-3)">{EN_DE('One price. Yours to keep.', 'Ein Preis. Dauerhaft Ihre.')}</h2>
      <ol class="steps-buy">
        <li><div><b>{EN_DE('Enter your name', 'Namen eingeben')}</b>{EN_DE('The licence is issued in this name.', 'Die Lizenz wird auf diesen Namen ausgestellt.')}</div></li>
        <li><div><b>{EN_DE('Pay with PayPal', 'Mit PayPal bezahlen')}</b>{EN_DE('With your PayPal account or the other payment methods PayPal offers you.', 'Mit Ihrem PayPal-Konto oder den anderen Zahlungsarten, die PayPal Ihnen anbietet.')}</div></li>
        <li><div><b>{EN_DE('Activate right away', 'Sofort aktivieren')}</b>{EN_DE('Your key appears on this page and arrives by email with your receipt. In Paper2Talk, click <i>Licence</i>, paste the key and click <i>Activate</i>.', 'Ihr Schlüssel erscheint auf dieser Seite und kommt per E-Mail mit Ihrer Quittung. Klicken Sie in Paper2Talk auf <i>Licence</i>, fügen Sie den Schlüssel ein und klicken Sie auf <i>Activate</i>.')}</div></li>
      </ol>
    </div>
    <div class="price-card" id="checkout">
      <div class="amt">29,99&nbsp;€<small>{EN_DE('one-time', 'einmalig')}</small></div>
      <ul>
        <li>{EN_DE('Unlimited videos', 'Unbegrenzt viele Videos')}</li>
        <li>{EN_DE('One user, on your own computers', 'Ein Nutzer, auf den eigenen Rechnern')}</li>
        <li>{EN_DE('Offline activation, no subscription', 'Offline-Aktivierung, kein Abo')}</li>
      </ul>
      <p class="tax">{EN_DE('Final price. As a small business under § 19 UStG, no VAT is charged. Optional paid AI or voice services are billed by their providers.', 'Endpreis. Gemäß § 19 UStG wird keine Umsatzsteuer berechnet. Optionale kostenpflichtige KI- oder Stimmdienste rechnen die Anbieter selbst ab.')}</p>
      <div class="co-form" id="co-form">
        <label class="co-label" for="lic-name">{EN_DE('Name on the licence', 'Name auf der Lizenz')}</label>
        <input class="co-input" id="lic-name" type="text" maxlength="200" autocomplete="name" placeholder="Dr. Jane Doe">
        <label class="co-check"><input type="checkbox" id="lic-consent"><span>{EN_DE('I accept the <a href="terms">terms of sale</a>. I expressly agree that you begin delivering the licence before the end of the withdrawal period, and I know that I lose my <a href="terms#withdrawal">right of withdrawal</a> once delivery has begun.', 'Ich akzeptiere die <a href="terms">AGB</a>. Ich stimme ausdrücklich zu, dass Sie vor Ablauf der Widerrufsfrist mit der Lieferung der Lizenz beginnen, und weiß, dass ich mein <a href="terms#withdrawal">Widerrufsrecht</a> mit Beginn der Lieferung verliere.')}</span></label>
        <div class="co-summary"><span>{EN_DE('Paper2Talk licence · 1 user', 'Paper2Talk-Lizenz · 1 Nutzer')}</span><b>29,99&nbsp;€</b></div>
        <button type="button" class="btn btn-primary" id="co-continue">{EN_DE('Continue to payment', 'Weiter zur Zahlung')}<span class="arr" aria-hidden="true">→</span></button>
        <p class="tax">{EN_DE('PayPal is loaded only after you click “Continue to payment”.', 'PayPal wird erst geladen, wenn Sie auf „Weiter zur Zahlung“ klicken.')}</p>
      </div>
      <div id="paypal-area" hidden>
        <p class="co-pay-note">{EN_DE('Buy now, payment required: complete the purchase with the button below.', 'Zahlungspflichtig bestellen: Schließen Sie den Kauf mit dem Button unten ab.')}</p>
        <div id="paypal-buttons"></div>
        <button type="button" class="quiet-link" id="co-back">{EN_DE('← Change name', '← Namen ändern')}</button>
      </div>
      <p class="co-msg" id="co-msg" role="status" hidden></p>
      <div class="co-result" id="co-result" hidden>
        <b id="co-key-label">{EN_DE('Thank you! Your licence key:', 'Vielen Dank! Ihr Lizenzschlüssel:')}</b>
        <textarea id="co-key" readonly rows="5" aria-labelledby="co-key-label"></textarea>
        <button type="button" class="btn btn-primary" id="co-copy">{EN_DE('Copy key', 'Schlüssel kopieren')}</button>
        <p class="tax" id="co-mailnote"></p>
      </div>
      <p class="tax">{EN_DE('Prefer an invoice or bank transfer? Write to', 'Lieber Rechnung oder Überweisung? Schreiben Sie an')} <code id="mail">deepqscience@gmail.com</code> <button type="button" class="copy" id="copymail">{EN_DE('Copy', 'Kopieren')}</button></p>
    </div>
  </div>
</section>

<section class="block" id="help">
  <div class="wrap">
    <div style="display:grid;gap:18px;max-width:760px">
      <p class="label">{EN_DE('Help and questions', 'Hilfe und Fragen')}</p>
      <h2 style="font-size:var(--step-3)">{EN_DE('Before and after you buy.', 'Vor und nach dem Kauf.')}</h2>
    </div>
    <div class="faq">
      <details><summary>{EN_DE('Is my paper uploaded anywhere?', 'Wird mein Artikel irgendwo hochgeladen?')}</summary><p>{EN_DE('Not in the free mode: the script, the voices and the video are made on your computer. If you choose Claude as the writer, or online voices, the text needed for that step is sent to that provider with your own key.', 'Nicht im kostenlosen Modus: Skript, Stimmen und Video entstehen auf Ihrem Rechner. Wenn Sie Claude als Autor oder Online-Stimmen wählen, wird der dafür nötige Text mit Ihrem eigenen Schlüssel an diesen Anbieter gesendet.')}</p></details>
      <details><summary>{EN_DE('How long does a video take?', 'Wie lange dauert ein Video?')}</summary><p>{EN_DE('With still portraits, a few minutes on a recent laptop. Animated faces take much longer without a graphics card. The progress bar shows an estimate that learns from your computer.', 'Mit Standbildern einige Minuten auf einem aktuellen Laptop. Animierte Gesichter dauern ohne Grafikkarte deutlich länger. Der Fortschrittsbalken zeigt eine Schätzung, die aus Ihrem Rechner lernt.')}</p></details>
      <details><summary>{EN_DE('Can I use the videos publicly?', 'Darf ich die Videos öffentlich zeigen?')}</summary><p>{EN_DE('Yes, the videos you make are yours. Make sure you may use the paper and its figures, for example your own work or an article under an open licence, and check every video before you publish it.', 'Ja, die erstellten Videos gehören Ihnen. Achten Sie darauf, dass Sie den Artikel und seine Abbildungen verwenden dürfen, etwa eigene Arbeiten oder Artikel unter offener Lizenz, und prüfen Sie jedes Video vor der Veröffentlichung.')}</p></details>
      <details><summary>{EN_DE('I lost my licence key, or changed computer.', 'Ich habe meinen Schlüssel verloren oder den Rechner gewechselt.')}</summary><p>{EN_DE('The key is in the email you received after buying. You can enter it on another of your own computers. If you cannot find the email, write to us with your name and the date of purchase.', 'Der Schlüssel steht in der E-Mail, die Sie nach dem Kauf erhalten haben. Sie können ihn auf einem weiteren eigenen Rechner eingeben. Falls Sie die E-Mail nicht finden, schreiben Sie uns mit Ihrem Namen und dem Kaufdatum.')}</p></details>
      <details><summary>{EN_DE('Paper2Talk says “This is a DeepQ Manuscript key”.', 'Paper2Talk meldet „This is a DeepQ Manuscript key“.')}</summary><p>{EN_DE('Each program has its own key. Paper2Talk keys start with <code>DQP1.</code>, DeepQ Manuscript keys with <code>DQM1.</code>.', 'Jedes Programm hat seinen eigenen Schlüssel. Paper2Talk-Schlüssel beginnen mit <code>DQP1.</code>, DeepQ-Manuscript-Schlüssel mit <code>DQM1.</code>.')}</p></details>
      <details><summary>{EN_DE('Does it run on macOS?', 'Läuft es unter macOS?')}</summary><p>{EN_DE('Not yet. The current version is for Windows 10 and 11 and for 64-bit Linux.', 'Noch nicht. Die aktuelle Version ist für Windows 10 und 11 und für 64-Bit-Linux.')}</p></details>
      <details><summary>{EN_DE('Do you offer licences for groups or institutes?', 'Gibt es Lizenzen für Gruppen oder Institute?')}</summary><p>{EN_DE('Yes. Write to us with the number of users and we will send you an offer.', 'Ja. Schreiben Sie uns die Anzahl der Nutzer, und wir senden Ihnen ein Angebot.')}</p></details>
      <details><summary>{EN_DE('Something does not work.', 'Etwas funktioniert nicht.')}</summary><p>{EN_DE('Write to us at <a href="mailto:deepqscience@gmail.com">deepqscience@gmail.com</a> or through the <a href="/#kontakt">contact form</a>. Please mention your system and the version number shown at the bottom of the Paper2Talk window.', 'Schreiben Sie uns an <a href="mailto:deepqscience@gmail.com">deepqscience@gmail.com</a> oder über das <a href="/#kontakt">Kontaktformular</a>. Bitte nennen Sie Ihr System und die Versionsnummer unten im Paper2Talk-Fenster.')}</p></details>
    </div>
  </div>
</section>
</main>
"""

# Footer and script: the Manuscript page's, with the checkout asking for product "paper2talk".
tail = src[src.index('<footer>'):]
for a, b in [("fetch('/api/config')", "fetch('/api/config?product=paper2talk')"),
             ("post('/api/create-order',{name:$('lic-name').value.trim(),consent:$('lic-consent').checked})",
              "post('/api/create-order',{product:'paper2talk',name:$('lic-name').value.trim(),consent:$('lic-consent').checked})")]:
    assert a in tail, a
    tail = tail.replace(a, b)

DOWNLOADS_JS = """<script>
/* Download links, sizes and checksums come from the same file the program reads for its updates. */
(function(){
  const mb=n=>(n/1e6).toFixed(0)+' MB';
  fetch('/paper2talk/latest.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(d=>{
    if(!d)return;
    for(const os of ['windows','linux']){
      const p=d[os], box=document.getElementById('dl-'+os); if(!p||!box)continue;
      const name=p.url.split('/').pop();
      box.querySelector('.btn').href=p.url;
      box.querySelector('.file').textContent=name;
      box.querySelector('.info').innerHTML='<span class="en">Version '+d.version+(p.size?' · '+mb(p.size):'')+'</span><span class="de">Version '+d.version+(p.size?' · '+mb(p.size):'')+'</span>';
      box.querySelector('.sha').textContent='SHA-256: '+p.sha256;
      if(os==='windows'){const exe=/\\.exe$/i.test(name);box.querySelector('.how-exe').hidden=!exe;box.querySelector('.how-zip').hidden=exe;}
    }
  }).catch(()=>{});
})();
</script>
"""
tail = tail.replace('</body>', DOWNLOADS_JS + '</body>')

out = head + EXTRA_CSS + BODY + tail
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_chrome import chrome  # the site-wide menu and footer
out = chrome(out)
(SITE / 'paper2talk.html').write_text(out, encoding='utf-8')
print('wrote site/paper2talk.html', len(out), 'bytes')
