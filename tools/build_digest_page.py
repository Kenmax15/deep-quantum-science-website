"""Generates site/arxiv-digest.html, the sign-up page of the free arXiv digest.

The page reuses the styles, navigation behaviour and footer of the homepage
(site/index.html), so it stays in step with the site's design. Run it after
changing the homepage styles, then run tools/site_polish.py as for any page.

    python tools/build_digest_page.py
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

TITLE = "Free arXiv digest · Deep Quantum Science"
DESC = ("A free daily email with the new arXiv papers closest to your research, in English, French, "
        "German or Spanish. No AI subscription, no account.")
URL = "https://deep-quantum-science.com/arxiv-digest"

# arXiv categories offered as chips; any other category can be typed in.
CATEGORIES = [
    ("quant-ph", "Quantum physics"),
    ("cond-mat.str-el", "Strongly correlated electrons"),
    ("cond-mat.dis-nn", "Disordered systems & neural networks"),
    ("cond-mat.mes-hall", "Mesoscale & nanoscale"),
    ("cond-mat.stat-mech", "Statistical mechanics"),
    ("cond-mat.supr-con", "Superconductivity"),
    ("cond-mat.mtrl-sci", "Materials science"),
    ("cond-mat.quant-gas", "Quantum gases"),
    ("math-ph", "Mathematical physics"),
    ("hep-th", "High-energy theory"),
    ("physics.comp-ph", "Computational physics"),
    ("physics.optics", "Optics"),
    ("cs.LG", "Machine learning"),
    ("stat.ML", "Statistics · ML"),
]

DIGEST_LANGS = [("en", "English"), ("fr", "Français"), ("de", "Deutsch"), ("es", "Español")]

EXTRA_CSS = """
<style id="digest-page">
.digest-intro h1{font-size:var(--step-4);line-height:1.02;margin-top:18px}
.digest-intro .lead{margin-top:22px}
.facts-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}
.facts-row>span{padding:8px 14px;border-radius:999px;border:1px solid var(--rule);font:500 13.5px/1.3 var(--sans);color:var(--text-2)}
.cform fieldset{border:0;margin:0;padding:0;display:grid;gap:10px;min-width:0}
.cform legend{font:500 14px/1.4 var(--sans);color:var(--text);padding:0;margin-bottom:10px}
.cform legend small{color:var(--muted);font-weight:400;font-size:13px}
.seg.cats label{min-height:44px;padding:6px 13px;font-size:13px;line-height:1.35}
.seg.cats label code{font:500 12px/1 var(--mono);opacity:.75;margin-right:6px;white-space:nowrap}
.cform .group-err{margin:0;font-size:13.5px;line-height:1.45;color:var(--err)}
.cform .group-err:empty{display:none}
.example{display:block;margin:0;padding:8px 12px;border-radius:8px;background:color-mix(in srgb,var(--panel) 85%,transparent);border:1px solid var(--rule);font:400 13px/1.5 var(--mono);color:var(--muted);white-space:pre-line}
.how{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:34px}
.how div{padding:20px;border-radius:16px;border:1px solid var(--rule);background:color-mix(in srgb,var(--panel) 80%,transparent)}
.how b{display:block;font:500 var(--step-1)/1.25 var(--display);margin-bottom:8px;color:var(--text)}
.how p{margin:0;color:var(--text-2);font-size:15px;line-height:1.55}
.digest-ack{margin-top:26px;font-size:13px;color:var(--muted)}
</style>"""


def bi(en: str, de: str) -> str:
    return f'<span class="en">{en}</span><span class="de">{de}</span>'


def build() -> str:
    index = (SITE / "index.html").read_text(encoding="utf-8")
    head = index[: index.index("</head>")]
    head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>" + TITLE, head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + DESC, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + URL, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r"\g<1>" + TITLE, head)
    # The homepage's KaTeX equations are not used here.
    head = re.sub(r'<link rel="stylesheet" href="/?assets/katex/katex.min.css">\s*', "", head)
    head += EXTRA_CSS + "\n"

    footer = index[index.index("<footer>"): index.index("</footer>") + len("</footer>")]

    # Language / theme / mobile-menu script of the homepage, without its contact form and wave.
    script = index[index.index("<script>\n(function(){"):]
    base_js = script[: script.index("  /* contact form")]
    base_js = base_js.replace("if(window.__dqsWaveColors)window.__dqsWaveColors()", "")

    cats = "\n".join(
        f'            <input type="checkbox" name="categories" id="cat-{i}" value="{c}"'
        f'{" checked" if c == "quant-ph" else ""}><label for="cat-{i}"><code>{c}</code>{label}</label>'
        for i, (c, label) in enumerate(CATEGORIES)
    )
    langs = "\n".join(
        f'            <input type="radio" name="lang" id="dl-{code}" value="{code}"{" checked" if code == "en" else ""}>'
        f'<label for="dl-{code}">{name}</label>'
        for code, name in DIGEST_LANGS
    )

    nav = f"""<nav class="nav" aria-label="Main navigation">
  <div class="wrap">
    <a class="brand" href="./" aria-label="Deep Quantum Science">
      <img src="assets/logo-nav.webp" alt="" width="34" height="37">
      <span>Deep Quantum Science<small>Consulting · Regensburg</small></span>
    </a>
    <div class="links" id="nav-links">
      <a href="#signup">{bi("Sign up", "Anmelden")}</a>
      <a href="#how">{bi("How it works", "So funktioniert es")}</a>
      <a href="blog/">Blog</a>
      <a href="manuscript">DeepQ Manuscript</a>
      <a href="./">{bi("Main site", "Zur Startseite")}</a>
      <button type="button" class="links-theme" id="theme-toggle-2">{bi("Light / dark mode", "Hell / Dunkel")}</button>
      <a href="#signup" class="links-contact">{bi("Sign up free", "Kostenlos anmelden")}</a>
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
      <a class="btn btn-primary" href="#signup">{bi("Sign up free", "Kostenlos anmelden")}</a>
      <button type="button" class="menu-btn" id="menu-toggle" aria-expanded="false" aria-controls="nav-links"><span class="sr">{bi("Menu", "Menü")}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path class="l1" d="M4 7h16"/><path class="l2" d="M4 12h16"/><path class="l3" d="M4 17h16"/></svg>
      </button>
    </div>
  </div>
</nav>"""

    main = f"""<main>
<section class="contact" id="signup">
  <div class="wrap">
    <div class="contact-intro digest-intro">
      <p class="label">{bi("Free service · arXiv", "Kostenloser Dienst · arXiv")}</p>
      <h1>{bi('Your daily arXiv, <em class="mint">chosen for you.</em>', 'Ihr tägliches arXiv, <em class="mint">für Sie ausgewählt.</em>')}</h1>
      <p class="lead">{bi(
        "Every weekday morning, the new arXiv papers closest to your research, in your inbox. No AI subscription, no account, no cost.",
        "Jeden Werktagmorgen die neuen arXiv-Paper, die Ihrer Forschung am nächsten sind, in Ihrem Postfach. Ohne KI-Abo, ohne Konto, kostenlos.")}</p>
      <div class="facts-row">
        <span>{bi("Free", "Kostenlos")}</span>
        <span>{bi("English · Français · Deutsch · Español", "English · Français · Deutsch · Español")}</span>
        <span>{bi("Unsubscribe in one click", "Abmeldung mit einem Klick")}</span>
      </div>
      <ol class="next">
        <li>{bi("You describe your research topics below.", "Sie beschreiben unten Ihre Forschungsthemen.")}</li>
        <li>{bi("You confirm your email address with the link we send you.", "Sie bestätigen Ihre E-Mail-Adresse über den Link, den wir Ihnen senden.")}</li>
        <li>{bi("From the next weekday, your digest arrives each morning, written to you in your language.", "Ab dem nächsten Werktag kommt Ihr Überblick jeden Morgen, in Ihrer Sprache an Sie gerichtet.")}</li>
      </ol>
    </div>
    <div class="contact-card">
      <form id="digest-form" class="cform" action="/api/digest-subscribe" method="post" novalidate>
        <div class="field">
          <label for="dg-email">{bi("Email", "E-Mail")}</label>
          <input id="dg-email" name="email" type="email" autocomplete="email" required maxlength="254" aria-describedby="dg-email-err">
          <p class="err" id="dg-email-err" aria-live="polite"></p>
        </div>
        <div class="field">
          <label for="dg-name">{bi("How should we address you?", "Wie sollen wir Sie ansprechen?")} <small>{bi("(optional)", "(optional)")}</small></label>
          <input id="dg-name" name="name" type="text" autocomplete="name" maxlength="80" placeholder="Dr. Jane Doe">
        </div>
        <fieldset>
          <legend>{bi("Language of your digest", "Sprache Ihres Überblicks")}</legend>
          <div class="seg">
{langs}
          </div>
        </fieldset>
        <fieldset aria-describedby="dg-cats-err">
          <legend>{bi("arXiv categories to follow", "arXiv-Kategorien")}</legend>
          <div class="seg cats">
{cats}
          </div>
          <div class="field">
            <label for="dg-cats-other">{bi("Other categories", "Weitere Kategorien")} <small>{bi("(optional, e.g. gr-qc, q-bio.NC)", "(optional, z. B. gr-qc, q-bio.NC)")}</small></label>
            <input id="dg-cats-other" type="text" maxlength="200" autocomplete="off" spellcheck="false">
          </div>
          <p class="group-err" id="dg-cats-err" aria-live="polite"></p>
        </fieldset>
        <div class="field">
          <label for="dg-topics">{bi("Your research topics, one per line, in English", "Ihre Forschungsthemen, eines pro Zeile, auf Englisch")}</label>
          <textarea id="dg-topics" name="topics" rows="5" required maxlength="1300" aria-describedby="dg-topics-hint dg-topics-err"></textarea>
          <p class="hint" id="dg-topics-hint">{bi("Up to 6 short descriptions. English gives the best matches, because arXiv abstracts are in English. For example:", "Bis zu 6 kurze Beschreibungen. Englisch liefert die besten Treffer, weil arXiv-Abstracts englisch sind. Zum Beispiel:")}</p>
          <p class="example">Many-body localization and level statistics in spin chains
Landau-Zener transitions in driven two-level systems</p>
          <p class="err" id="dg-topics-err" aria-live="polite"></p>
        </div>
        <div class="field">
          <label for="dg-papers">{bi("Your own arXiv papers", "Ihre eigenen arXiv-Paper")} <small>{bi("(optional, up to 5 identifiers)", "(optional, bis zu 5 Kennungen)")}</small></label>
          <input id="dg-papers" name="papers" type="text" maxlength="200" autocomplete="off" spellcheck="false" placeholder="2506.23385, 2504.11917">
          <p class="hint">{bi("We also look for new papers very close to these.", "Wir suchen zusätzlich nach neuen Papern, die diesen sehr ähnlich sind.")}</p>
        </div>
        <div class="hp" aria-hidden="true"><label for="dg-website">Website</label><input id="dg-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
        <input type="hidden" name="t" id="dg-t">
        <div class="field check">
          <input id="dg-consent" name="consent" type="checkbox" required aria-describedby="dg-consent-err">
          <label for="dg-consent">{bi(
            'I would like to receive the daily arXiv digest by email. I agree that my email address, name and topics are stored and used for this, as described in the <a href="datenschutz#digest">privacy policy</a>. I can unsubscribe at any time with the link in every email.',
            'Ich möchte den täglichen arXiv-Überblick per E-Mail erhalten. Ich bin einverstanden, dass meine E-Mail-Adresse, mein Name und meine Themen dafür gespeichert und verwendet werden, wie in der <a href="datenschutz#arxiv-ueberblick">Datenschutzerklärung</a> beschrieben. Ich kann mich jederzeit über den Link in jeder E-Mail abmelden.')}</label>
          <p class="err" id="dg-consent-err" aria-live="polite"></p>
        </div>
        <button class="btn btn-primary" type="submit" id="dg-send">{bi("Send me the confirmation link", "Bestätigungslink senden")}<span class="arr" aria-hidden="true">→</span></button>
        <p class="status" id="dg-status" role="status" aria-live="polite"></p>
      </form>
      <div class="sent" id="dg-sent" hidden>
        <h3 id="dg-sent-title" tabindex="-1"></h3>
        <p>{bi('We have sent a confirmation link to <b class="sent-mail"></b>. Click it to start your digest. The link is valid for 48 hours.', 'Wir haben einen Bestätigungslink an <b class="sent-mail"></b> gesendet. Klicken Sie darauf, um Ihren Überblick zu starten. Der Link ist 48 Stunden gültig.')}</p>
        <p class="req-note">{bi("Nothing in your inbox after a few minutes? Please check your spam folder.", "Nach einigen Minuten nichts im Postfach? Bitte sehen Sie im Spam-Ordner nach.")}</p>
      </div>
    </div>
  </div>
</section>

<section class="block" id="how">
  <div class="wrap">
    <p class="label">{bi("How it works", "So funktioniert es")}</p>
    <h2 style="font-size:var(--step-3);margin-top:18px">{bi("Fewer papers, closer to your work.", "Weniger Paper, näher an Ihrer Arbeit.")}</h2>
    <div class="how">
      <div><b>{bi("Every new paper is read", "Jedes neue Paper wird gelesen")}</b><p>{bi("Each weekday we take all new submissions in your categories from arXiv.", "Jeden Werktag nehmen wir alle Neueinreichungen Ihrer Kategorien von arXiv.")}</p></div>
      <div><b>{bi("Ranked by meaning", "Nach Bedeutung sortiert")}</b><p>{bi("A semantic model compares each abstract with your topics and your own papers, not just keywords.", "Ein semantisches Modell vergleicht jedes Abstract mit Ihren Themen und Ihren eigenen Papern, nicht nur mit Stichwörtern.")}</p></div>
      <div><b>{bi("No filler", "Keine Lückenfüller")}</b><p>{bi("At most 8 papers. On a day without a close match, we tell you in one line.", "Höchstens 8 Paper. An einem Tag ohne passenden Treffer sagen wir es Ihnen in einer Zeile.")}</p></div>
    </div>
    <p class="digest-ack">{bi("Thank you to arXiv for use of its open access interoperability. This service is not affiliated with or endorsed by arXiv.", "Vielen Dank an arXiv für die Nutzung seiner Open-Access-Schnittstellen. Dieser Dienst steht in keiner Verbindung zu arXiv und wird nicht von arXiv unterstützt.")}</p>
  </div>
</section>
</main>"""

    form_js = r"""
  /* sign-up form: checked in the browser, then again on the server */
  const M={en:{email:'Please enter a valid email address, for example name@example.com.',cats:'Please choose at least one arXiv category.',topics:'Please describe at least one research topic.',consent:'Please agree so that we can send you the digest.',sending:'Sending…',rate:'Too many sign-ups in a short time. Please try again in an hour.',busy:'Many sign-ups today. Please try again tomorrow.',stale:'The page was open for a long time. Please send the form again.',fail:'Something went wrong. Please try again, or write to deepqscience@gmail.com.'},
           de:{email:'Bitte geben Sie eine gültige E-Mail-Adresse ein, zum Beispiel name@beispiel.de.',cats:'Bitte wählen Sie mindestens eine arXiv-Kategorie.',topics:'Bitte beschreiben Sie mindestens ein Forschungsthema.',consent:'Bitte stimmen Sie zu, damit wir Ihnen den Überblick senden können.',sending:'Wird gesendet…',rate:'Zu viele Anmeldungen in kurzer Zeit. Bitte versuchen Sie es in einer Stunde erneut.',busy:'Heute gab es viele Anmeldungen. Bitte versuchen Sie es morgen erneut.',stale:'Die Seite war lange geöffnet. Bitte senden Sie das Formular erneut.',fail:'Etwas ist schiefgelaufen. Bitte versuchen Sie es erneut oder schreiben Sie an deepqscience@gmail.com.'}};
  const both=k=>'<span class="en">'+M.en[k]+'</span><span class="de">'+M.de[k]+'</span>';
  const $=id=>document.getElementById(id);
  const form=$('digest-form');
  const tf=$('dg-t');tf.value=String(Date.now());
  form.addEventListener('focusin',()=>{if(Date.now()-Number(tf.value)>3600e3)tf.value=String(Date.now())});
  const catRe=/^[a-z-]+(\.[A-Za-z-]+)?$/;
  const cats=()=>[...form.querySelectorAll('input[name=categories]:checked')].map(i=>i.value).concat($('dg-cats-other').value.split(/[\s,;]+/).map(s=>s.trim()).filter(s=>catRe.test(s)));
  const topics=()=>$('dg-topics').value.split('\n').map(s=>s.trim()).filter(s=>s.length>=3);
  const checks={email:()=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test($('dg-email').value.trim()),cats:()=>cats().length>0,topics:()=>topics().length>0,consent:()=>$('dg-consent').checked};
  const ids={email:'dg-email',cats:'dg-cats',topics:'dg-topics',consent:'dg-consent'};
  function show(k,ok){const el=$(ids[k]+'-err');el.innerHTML=ok?'':both(k);const inp=$(ids[k]);if(inp)inp.setAttribute('aria-invalid',String(!ok));}
  $('dg-email').addEventListener('blur',()=>{if($('dg-email').value)show('email',checks.email())});
  $('dg-consent').addEventListener('change',()=>show('consent',checks.consent()));
  form.querySelectorAll('input[name=categories]').forEach(i=>i.addEventListener('change',()=>{if($('dg-cats-err').innerHTML)show('cats',checks.cats())}));
  const st=$('dg-status'),btn=$('dg-send');
  const say=(k,cls)=>{st.className='status'+(cls?' '+cls:'');st.innerHTML=both(k)};
  const greet={en:n=>n?'Almost done, '+n+'. Please check your inbox.':'Almost done. Please check your inbox.',de:n=>n?'Fast geschafft, '+n+'. Bitte sehen Sie in Ihr Postfach.':'Fast geschafft. Bitte sehen Sie in Ihr Postfach.'};
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    let first=null;
    Object.keys(checks).forEach(k=>{const ok=checks[k]();show(k,ok);if(!ok&&!first)first=$(ids[k])||form.querySelector('input[name=categories]');});
    if(first){first.focus();return;}
    btn.disabled=true;say('sending');
    try{
      const lang=(form.querySelector('input[name=lang]:checked')||{}).value||'en';
      const body={email:$('dg-email').value,name:$('dg-name').value,lang,categories:cats(),topics:topics(),papers:$('dg-papers').value,consent:$('dg-consent').checked,website:$('dg-website').value,t:Number(tf.value),page_lang:root.dataset.lang};
      const r=await fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      const d=await r.json().catch(()=>({}));
      if(r.ok&&d.ok){
        const n=body.name.trim();
        const h=$('dg-sent-title');h.textContent='';['en','de'].forEach(l=>{const s=document.createElement('span');s.className=l;s.textContent=greet[l](n);h.appendChild(s)});
        document.querySelectorAll('.sent-mail').forEach(b=>b.textContent=body.email.trim());
        st.className='status';st.textContent='';form.hidden=true;$('dg-sent').hidden=false;$('dg-sent-title').focus();
      }else if(d.error==='stale'){tf.value=String(Date.now()-5000);say('stale','bad');}
      else{say(r.status===429?'rate':d.error==='busy'?'busy':'fail','bad');
        if(d.fields)Object.keys(d.fields).forEach(k=>{const key=k==='categories'?'cats':k;if(ids[key])show(key,false)});}
    }catch(err){say('fail','bad');}
    btn.disabled=false;
  });
})();
</script>"""

    return (head + "</head>\n<body>\n" + nav + "\n\n" + main + "\n\n" + footer + "\n\n"
            + base_js + form_js + "\n</body>\n</html>\n")


if __name__ == "__main__":
    out = SITE / "arxiv-digest.html"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
