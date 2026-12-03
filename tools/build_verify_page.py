"""Generates site/verify.html, the request page of the paper verification service.

Like tools/build_digest_page.py, it reuses the homepage's head, styles, navigation script and footer.

    python tools/build_verify_page.py
"""
from __future__ import annotations

import pathlib
import re

from build_digest_page import EXTRA_CSS, SITE, bi

TITLE = "Verify the calculations of your paper · Deep Quantum Science"
DESC = ("An independent check of the analytical calculations of your arXiv paper, with a PDF report "
        "that cites your equation numbers. Your first paper as an author is free.")
URL = "https://deep-quantum-science.com/verify"
PRICE = "49"

CSS = EXTRA_CSS.replace('id="digest-page"', 'id="verify-page"') + """
<style>
.sample{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,400px));gap:18px;margin-top:30px}
.sample a{display:block;padding:20px;border-radius:16px;border:1px solid var(--rule);text-decoration:none;color:var(--text);background:color-mix(in srgb,var(--panel) 80%,transparent)}
.sample a b{display:block;font:500 var(--step-1)/1.25 var(--display);margin-bottom:6px}
.sample a span{color:var(--text-2);font-size:15px}
.price{font:500 var(--step-2)/1.1 var(--display);margin-top:6px}
</style>"""


def build() -> str:
    index = (SITE / "index.html").read_text(encoding="utf-8")
    head = index[: index.index("</head>")]
    head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', head)
    for prop, val in (("og:title", TITLE), ("og:description", DESC), ("og:url", URL), ("og:image:alt", TITLE)):
        head = re.sub(rf'(<meta property="{prop}" content=")[^"]*', r"\g<1>" + val, head)
    head = re.sub(r'<link rel="stylesheet" href="assets/katex/katex.min.css">\s*', "", head)
    head += CSS + "\n"
    footer = index[index.index("<footer>"): index.index("</footer>") + len("</footer>")]
    script = index[index.index("<script>\n(function(){"):]
    base_js = script[: script.index("  /* contact form")].replace("if(window.__dqsWaveColors)window.__dqsWaveColors()", "")

    nav = f"""<nav class="nav" aria-label="Main navigation">
  <div class="wrap">
    <a class="brand" href="./" aria-label="Deep Quantum Science">
      <img src="assets/logo-nav.webp" alt="" width="34" height="37">
      <span>Deep Quantum Science<small>Consulting · Regensburg</small></span>
    </a>
    <div class="links" id="nav-links">
      <a href="#request">{bi("Request", "Anfragen")}</a>
      <a href="#how">{bi("How it works", "So funktioniert es")}</a>
      <a href="arxiv-digest">{bi("arXiv digest", "arXiv-Überblick")}</a>
      <a href="manuscript">DeepQ Manuscript</a>
      <a href="./">{bi("Main site", "Zur Startseite")}</a>
      <button type="button" class="links-theme" id="theme-toggle-2">{bi("Light / dark mode", "Hell / Dunkel")}</button>
      <a href="#request" class="links-contact">{bi("Check my paper", "Paper prüfen")}</a>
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
      <a class="btn btn-primary" href="#request">{bi("Check my paper", "Paper prüfen")}</a>
      <button type="button" class="menu-btn" id="menu-toggle" aria-expanded="false" aria-controls="nav-links"><span class="sr">{bi("Menu", "Menü")}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path class="l1" d="M4 7h16"/><path class="l2" d="M4 12h16"/><path class="l3" d="M4 17h16"/></svg>
      </button>
    </div>
  </div>
</nav>"""

    main = f"""<main>
<section class="contact" id="request">
  <div class="wrap">
    <div class="contact-intro digest-intro">
      <p class="label">{bi("Service · paper verification", "Dienst · Paper-Prüfung")}</p>
      <h1>{bi('Are the equations in your paper <em class="mint">right as printed?</em>', 'Stimmen die Gleichungen Ihres Papers <em class="mint">so, wie sie gedruckt sind?</em>')}</h1>
      <p class="lead">{bi(
        "We check the analytical calculations of your arXiv paper against independent computations and send you a PDF report: what holds, what is wrong, and the corrected form, by printed equation number.",
        "Wir prüfen die analytischen Rechnungen Ihres arXiv-Papers mit unabhängigen Rechnungen und senden Ihnen einen PDF-Bericht: was stimmt, was falsch ist und die korrigierte Form, mit den gedruckten Gleichungsnummern.")}</p>
      <div class="facts-row">
        <span>{bi("First paper free for authors", "Erstes Paper für Autoren kostenlos")}</span>
        <span>{bi(f"Then {PRICE} € per paper", f"Danach {PRICE} € pro Paper")}</span>
        <span>{bi("Report in English, within ~2 working days", "Bericht auf Englisch, in ca. 2 Werktagen")}</span>
      </div>
      <ol class="next">
        <li>{bi("You give the arXiv identifier and your name as it appears on the paper.", "Sie geben die arXiv-Kennung und Ihren Namen wie auf dem Paper an.")}</li>
        <li>{bi("You confirm your email address. If you are an author and have not used your free check, the paper goes straight into the queue; otherwise you pay with PayPal.", "Sie bestätigen Ihre E-Mail-Adresse. Sind Sie Autor und haben Ihre kostenlose Prüfung noch nicht genutzt, kommt das Paper direkt in die Warteschlange; sonst zahlen Sie mit PayPal.")}</li>
        <li>{bi("A physicist reads the report, then it is emailed to you.", "Ein Physiker liest den Bericht, dann wird er Ihnen per E-Mail gesendet.")}</li>
      </ol>
    </div>
    <div class="contact-card">
      <form id="vf-form" class="cform" action="/api/verify-request" method="post" novalidate>
        <div class="field">
          <label for="vf-arxiv">{bi("arXiv identifier or link", "arXiv-Kennung oder Link")}</label>
          <input id="vf-arxiv" name="arxiv" type="text" required maxlength="80" autocomplete="off" spellcheck="false" placeholder="2506.23385">
          <p class="err" id="vf-arxiv-err" aria-live="polite"></p>
        </div>
        <div class="field">
          <label for="vf-name">{bi("Your name, as on the paper", "Ihr Name, wie auf dem Paper")}</label>
          <input id="vf-name" name="name" type="text" required autocomplete="name" maxlength="120" placeholder="Jane Doe">
          <p class="err" id="vf-name-err" aria-live="polite"></p>
        </div>
        <div class="field">
          <label for="vf-email">{bi("Email", "E-Mail")}</label>
          <input id="vf-email" name="email" type="email" required autocomplete="email" maxlength="254">
          <p class="err" id="vf-email-err" aria-live="polite"></p>
        </div>
        <div class="field check">
          <input id="vf-author" name="author" type="checkbox">
          <label for="vf-author">{bi("I am an author of this paper.", "Ich bin Autor bzw. Autorin dieses Papers.")}</label>
        </div>
        <div class="field">
          <label for="vf-note">{bi("Anything we should focus on?", "Worauf sollen wir besonders achten?")} <small>{bi("(optional)", "(optional)")}</small></label>
          <textarea id="vf-note" name="note" rows="3" maxlength="1000" placeholder="{'e.g. Section 4, Eqs. (30)–(42)'}"></textarea>
        </div>
        <div class="hp" aria-hidden="true"><label for="vf-website">Website</label><input id="vf-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
        <input type="hidden" name="t" id="vf-t">
        <div class="field check">
          <input id="vf-consent" name="consent" type="checkbox" required>
          <label for="vf-consent">{bi(
            'I agree that my name, email address and request are stored and used to carry out the verification, as described in the <a href="datenschutz#verify">privacy policy</a>.',
            'Ich bin einverstanden, dass mein Name, meine E-Mail-Adresse und meine Anfrage zur Durchführung der Prüfung gespeichert und verwendet werden, wie in der <a href="datenschutz#paper-pruefung">Datenschutzerklärung</a> beschrieben.')}</label>
          <p class="err" id="vf-consent-err" aria-live="polite"></p>
        </div>
        <button class="btn btn-primary" type="submit" id="vf-send">{bi("Send me the confirmation link", "Bestätigungslink senden")}<span class="arr" aria-hidden="true">→</span></button>
        <p class="status" id="vf-status" role="status" aria-live="polite"></p>
      </form>
      <div class="sent" id="vf-sent" hidden>
        <h3 id="vf-sent-title" tabindex="-1"></h3>
        <p id="vf-sent-paper"></p>
        <p id="vf-sent-price"></p>
        <p>{bi('We have sent a confirmation link to <b class="sent-mail"></b>. It is valid for 48 hours.', 'Wir haben einen Bestätigungslink an <b class="sent-mail"></b> gesendet. Er ist 48 Stunden gültig.')}</p>
        <p class="req-note">{bi("Nothing in your inbox after a few minutes? Please check your spam folder.", "Nach einigen Minuten nichts im Postfach? Bitte sehen Sie im Spam-Ordner nach.")}</p>
      </div>
    </div>
  </div>
</section>

<section class="block" id="how">
  <div class="wrap">
    <p class="label">{bi("How it works", "So funktioniert es")}</p>
    <h2 style="font-size:var(--step-3);margin-top:18px">{bi("Independent, not a second reading.", "Unabhängig, nicht nur ein zweites Lesen.")}</h2>
    <div class="how">
      <div><b>{bi("Main results first", "Hauptergebnisse zuerst")}</b><p>{bi("Closed forms, limits, identities used later, initial conditions, scaling laws and every number quoted at a reference point.", "Geschlossene Formen, Grenzfälle, später benutzte Identitäten, Anfangsbedingungen, Skalengesetze und jede an einem Referenzpunkt angegebene Zahl.")}</p></div>
      <div><b>{bi("A different route to each result", "Ein anderer Weg zu jedem Ergebnis")}</b><p>{bi("Symbolic algebra, high-precision quadrature, direct integration of the original equations, CODATA constants. Numerical references must converge before any verdict.", "Symbolische Algebra, hochgenaue Quadratur, direkte Integration der Ausgangsgleichungen, CODATA-Konstanten. Numerische Referenzen müssen konvergieren, bevor ein Urteil fällt.")}</p></div>
      <div><b>{bi("Errors come with their correction", "Fehler mit ihrer Korrektur")}</b><p>{bi("When an equation fails, we look for the smallest change that makes it hold and verify it. The report cites your printed equation numbers.", "Wenn eine Gleichung nicht stimmt, suchen wir die kleinste Änderung, mit der sie stimmt, und prüfen sie. Der Bericht nennt Ihre gedruckten Gleichungsnummern.")}</p></div>
    </div>
    <p class="label" style="margin-top:46px">{bi("Sample reports", "Beispielberichte")}</p>
    <div class="sample">
      <a href="assets/verify/sample-2506.23385.pdf"><b>arXiv:2506.23385</b><span>{bi("Oscillatory integrals: 9 errors found, 4 corrections confirmed.", "Oszillierende Integrale: 9 Fehler gefunden, 4 Korrekturen bestätigt.")}</span></a>
    </div>
    <p class="digest-ack">{bi("The checks are run with the help of an AI system and every report is read by a physicist before it is sent. The verification covers the statements listed in the report, not the whole paper. Thank you to arXiv for use of its open access interoperability; this service is not affiliated with arXiv.", "Die Prüfungen werden mit Hilfe eines KI-Systems durchgeführt, und jeder Bericht wird vor dem Versand von einem Physiker gelesen. Die Prüfung umfasst die im Bericht aufgeführten Aussagen, nicht das ganze Paper. Vielen Dank an arXiv für die Nutzung seiner Open-Access-Schnittstellen; dieser Dienst steht in keiner Verbindung zu arXiv.")}</p>
  </div>
</section>
</main>"""

    form_js = r"""
  /* request form */
  const M={en:{arxiv:'Please enter an arXiv identifier such as 2506.23385.',notfound:'This paper was not found on arXiv. Please check the identifier.',name:'Please enter your name as it appears on the paper.',email:'Please enter a valid email address.',consent:'Please agree so that we can carry out the verification.',sending:'Checking the paper on arXiv…',rate:'Too many requests in a short time. Please try again in an hour.',busy:'Many requests today. Please try again tomorrow.',stale:'The page was open for a long time. Please send the form again.',fail:'Something went wrong. Please try again, or write to deepqscience@gmail.com.'},
           de:{arxiv:'Bitte geben Sie eine arXiv-Kennung wie 2506.23385 ein.',notfound:'Dieses Paper wurde auf arXiv nicht gefunden. Bitte prüfen Sie die Kennung.',name:'Bitte geben Sie Ihren Namen wie auf dem Paper ein.',email:'Bitte geben Sie eine gültige E-Mail-Adresse ein.',consent:'Bitte stimmen Sie zu, damit wir die Prüfung durchführen können.',sending:'Paper wird auf arXiv gesucht…',rate:'Zu viele Anfragen in kurzer Zeit. Bitte versuchen Sie es in einer Stunde erneut.',busy:'Heute gab es viele Anfragen. Bitte versuchen Sie es morgen erneut.',stale:'Die Seite war lange geöffnet. Bitte senden Sie das Formular erneut.',fail:'Etwas ist schiefgelaufen. Bitte versuchen Sie es erneut oder schreiben Sie an deepqscience@gmail.com.'}};
  const both=k=>'<span class="en">'+M.en[k]+'</span><span class="de">'+M.de[k]+'</span>';
  const bothT=(en,de)=>'<span class="en">'+en+'</span><span class="de">'+de+'</span>';
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const $=id=>document.getElementById(id);
  const form=$('vf-form');const tf=$('vf-t');tf.value=String(Date.now());
  form.addEventListener('focusin',()=>{if(Date.now()-Number(tf.value)>3600e3)tf.value=String(Date.now())});
  const idRe=/^(arxiv:)?(https?:\/\/(www\.)?arxiv\.org\/(abs|pdf)\/)?(\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?\/\d{7})(v\d+)?(\.pdf)?$/i;
  const checks={arxiv:()=>idRe.test($('vf-arxiv').value.trim()),name:()=>$('vf-name').value.trim().length>=3,email:()=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test($('vf-email').value.trim()),consent:()=>$('vf-consent').checked};
  function show(k,ok,msg){const el=$('vf-'+k+'-err');el.innerHTML=ok?'':both(msg||k);$('vf-'+k).setAttribute('aria-invalid',String(!ok));}
  ['arxiv','name','email'].forEach(k=>$('vf-'+k).addEventListener('blur',()=>{if($('vf-'+k).value)show(k,checks[k]())}));
  $('vf-consent').addEventListener('change',()=>show('consent',checks.consent()));
  const st=$('vf-status'),btn=$('vf-send');
  const say=(k,cls)=>{st.className='status'+(cls?' '+cls:'');st.innerHTML=both(k)};
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    let first=null;
    Object.keys(checks).forEach(k=>{const ok=checks[k]();show(k,ok);if(!ok&&!first)first=$('vf-'+k);});
    if(first){first.focus();return;}
    btn.disabled=true;say('sending');
    try{
      const body={arxiv:$('vf-arxiv').value,name:$('vf-name').value,email:$('vf-email').value,author:$('vf-author').checked,note:$('vf-note').value,consent:$('vf-consent').checked,website:$('vf-website').value,t:Number(tf.value),lang:root.dataset.lang};
      const r=await fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      const d=await r.json().catch(()=>({}));
      if(r.ok&&d.ok){
        const n=esc(body.name.trim());
        $('vf-sent-title').innerHTML=bothT('Almost done, '+n+'. Please check your inbox.','Fast geschafft, '+n+'. Bitte sehen Sie in Ihr Postfach.');
        $('vf-sent-paper').innerHTML=d.title?'<b>'+esc(d.title)+'</b>':'';
        $('vf-sent-price').innerHTML=d.free?bothT('As an author, this verification is free.','Als Autor ist diese Prüfung kostenlos.')
          :(body.author&&!d.author_found?bothT('We did not find your name among the authors on arXiv, so the verification is paid. If this is a mistake, reply to the confirmation email.','Wir haben Ihren Namen nicht in der Autorenliste auf arXiv gefunden, daher ist die Prüfung kostenpflichtig. Falls das ein Irrtum ist, antworten Sie auf die Bestätigungs-E-Mail.')
          :bothT('After confirming, you can pay with PayPal.','Nach der Bestätigung können Sie mit PayPal bezahlen.'));
        document.querySelectorAll('.sent-mail').forEach(b=>b.textContent=body.email.trim());
        st.className='status';st.textContent='';form.hidden=true;$('vf-sent').hidden=false;$('vf-sent-title').focus();
      }else if(d.error==='stale'){tf.value=String(Date.now()-5000);say('stale','bad');}
      else if(d.fields&&d.fields.arxiv==='not_found'){st.textContent='';show('arxiv',false,'notfound');$('vf-arxiv').focus();}
      else{say(r.status===429?'rate':d.error==='busy'?'busy':'fail','bad');if(d.fields)Object.keys(d.fields).forEach(k=>{if(checks[k])show(k,false)});}
    }catch(err){say('fail','bad');}
    btn.disabled=false;
  });
})();
</script>"""
    return (head + "</head>\n<body>\n" + nav + "\n\n" + main + "\n\n" + footer + "\n\n"
            + base_js + form_js + "\n</body>\n</html>\n")


if __name__ == "__main__":
    out = SITE / "verify.html"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.relative_to(SITE.parent)}")
