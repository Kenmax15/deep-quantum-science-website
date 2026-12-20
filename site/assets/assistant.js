/* Website assistant of Deep Quantum Science.
   A button at the bottom right opens a small chat. Questions go to /api/assistant (Workers AI,
   answers only from the site's content). The conversation stays in this browser tab
   (sessionStorage, needed for the chat itself, no cookies) and is not stored on the server.
   When the visitor wants to get in touch, the assistant shows a pre-filled form; the visitor
   checks it and sends it through the existing contact form endpoint (/api/contact). */
(function () {
  if (window.__dqsAssistant) return;
  window.__dqsAssistant = true;
  const root = document.documentElement;
  const de = () => root.dataset.lang === 'de';
  const T = (en, d) => (de() ? d : en);
  const bi = (en, d) => '<span class="en">' + en + '</span><span class="de">' + d + '</span>';
  const KEY = 'dqs-assistant-v1';
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  let state = { messages: [], open: false };
  try { const s = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (s && Array.isArray(s.messages)) state = s; } catch (e) {}
  const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify({ messages: state.messages.slice(-30), open: state.open })); } catch (e) {} };

  const css = `
#dqa-launch{position:fixed;z-index:900;right:max(18px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));display:inline-flex;align-items:center;gap:10px;min-height:52px;padding:0 20px 0 16px;border:0;border-radius:999px;cursor:pointer;
  background:linear-gradient(135deg,var(--btn-a,#92ffd8),var(--btn-b,#26a58e));color:var(--btn-ink,#062a24);font:600 15px/1 var(--sans,system-ui,sans-serif);box-shadow:0 10px 30px -8px rgba(0,0,0,.45);transition:transform .16s cubic-bezier(.23,1,.32,1),opacity .2s}
#dqa-launch:active{transform:scale(.96)}
#dqa-launch svg{width:22px;height:22px}
#dqa-launch[hidden]{display:none}
#dqa-panel{position:fixed;z-index:950;right:max(18px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));width:min(400px,calc(100vw - 24px));height:min(620px,calc(100dvh - 36px));display:flex;flex-direction:column;
  background:var(--panel,#150e3b);color:var(--text,#ecf5f3);border:1px solid var(--rule,#2a2360);border-radius:20px;box-shadow:0 24px 70px -20px rgba(0,0,0,.6);overflow:hidden;
  transform-origin:bottom right;transition:transform .22s cubic-bezier(.32,.72,0,1),opacity .18s ease}
#dqa-panel[hidden]{display:none}
#dqa-panel.closing{opacity:0;transform:scale(.96) translateY(8px)}
@media (max-width:520px){#dqa-panel{right:0;bottom:0;width:100vw;height:100dvh;border-radius:0;border:0}}
.dqa-head{display:flex;align-items:center;gap:10px;padding:14px 14px 12px 18px;border-bottom:1px solid var(--rule,#2a2360)}
.dqa-head b{font:500 18px/1.2 var(--display,Georgia,serif);flex:1}
.dqa-head small{display:block;font:400 12px/1.3 var(--sans,sans-serif);color:var(--muted,#aaa6cc);margin-top:2px}
.dqa-x{width:40px;height:40px;border-radius:999px;border:1px solid var(--rule,#2a2360);background:transparent;color:var(--text,#fff);cursor:pointer;display:grid;place-items:center}
.dqa-x:focus-visible,.dqa-send:focus-visible,.dqa-chip:focus-visible,#dqa-launch:focus-visible{outline:2px solid var(--mint,#92ffd8);outline-offset:2px}
.dqa-log{flex:1;overflow-y:auto;padding:16px 16px 6px;display:flex;flex-direction:column;gap:12px;overscroll-behavior:contain}
.dqa-msg{max-width:88%;padding:10px 14px;border-radius:16px;font:400 15px/1.55 var(--sans,sans-serif);word-wrap:break-word}
.dqa-msg p{margin:0 0 8px}.dqa-msg p:last-child{margin:0}
.dqa-msg ul{margin:4px 0 8px;padding-left:18px}.dqa-msg li{margin:2px 0}
.dqa-msg a{color:var(--mint,#92ffd8);text-underline-offset:3px}
.dqa-bot{align-self:flex-start;background:color-mix(in srgb,var(--navy,#0e082c) 70%,transparent);border:1px solid var(--rule,#2a2360);border-bottom-left-radius:6px}
.dqa-me{align-self:flex-end;background:var(--mint,#92ffd8);color:var(--mint-ink,#062a24);border-bottom-right-radius:6px}
.dqa-note{font:400 12px/1.45 var(--sans,sans-serif);color:var(--muted,#aaa6cc);padding:0 2px}
.dqa-note a{color:inherit}
.dqa-chips{display:flex;flex-wrap:wrap;gap:8px}
.dqa-chip{min-height:36px;padding:6px 12px;border-radius:999px;border:1px solid var(--field-line,#6b65a6);background:transparent;color:var(--text-2,#cfd3e6);font:500 13.5px/1.25 var(--sans,sans-serif);cursor:pointer;text-align:left}
.dqa-chip:hover{border-color:var(--mint,#92ffd8);color:var(--text,#fff)}
.dqa-dots{display:inline-flex;gap:4px}.dqa-dots i{width:6px;height:6px;border-radius:50%;background:var(--muted,#aaa6cc);animation:dqa-b 1s infinite}
.dqa-dots i:nth-child(2){animation-delay:.15s}.dqa-dots i:nth-child(3){animation-delay:.3s}
@keyframes dqa-b{0%,80%,100%{opacity:.3}40%{opacity:1}}
.dqa-form{display:flex;gap:8px;align-items:flex-end;padding:10px 12px 12px;border-top:1px solid var(--rule,#2a2360)}
.dqa-form textarea{flex:1;resize:none;field-sizing:content;max-height:120px;min-height:44px;padding:11px 14px;border-radius:14px;border:1px solid var(--field-line,#6b65a6);background:var(--navy,#0e082c);color:var(--text,#fff);font:400 15px/1.45 var(--sans,sans-serif)}
.dqa-form textarea:focus-visible{outline:2px solid var(--mint,#92ffd8);outline-offset:1px;border-color:transparent}
.dqa-send{width:44px;height:44px;flex:none;border:0;border-radius:999px;background:var(--mint,#92ffd8);color:var(--mint-ink,#062a24);cursor:pointer;display:grid;place-items:center}
.dqa-send[disabled]{opacity:.5;cursor:progress}
.dqa-card{align-self:stretch;display:grid;gap:10px;padding:14px;border-radius:16px;border:1px solid var(--teal,#26a58e);background:color-mix(in srgb,var(--teal,#26a58e) 10%,transparent)}
.dqa-card b{font:600 14px/1.4 var(--sans,sans-serif)}
.dqa-card label{display:grid;gap:4px;font:500 13px/1.3 var(--sans,sans-serif);color:var(--text-2,#cfd3e6)}
.dqa-card input[type=text],.dqa-card input[type=email],.dqa-card textarea{width:100%;padding:9px 12px;border-radius:10px;border:1px solid var(--field-line,#6b65a6);background:var(--navy,#0e082c);color:var(--text,#fff);font:400 14.5px/1.45 var(--sans,sans-serif)}
.dqa-card textarea{min-height:90px;resize:vertical}
.dqa-card .ck{grid-template-columns:auto 1fr;display:grid;gap:8px;align-items:start;font-weight:400;font-size:12.5px;line-height:1.45}
.dqa-card .ck input{width:18px;height:18px;margin-top:1px;accent-color:var(--teal,#26a58e)}
.dqa-card .ck a{color:var(--mint,#92ffd8)}
.dqa-card .go{min-height:42px;border:0;border-radius:999px;background:var(--mint,#92ffd8);color:var(--mint-ink,#062a24);font:600 14.5px var(--sans,sans-serif);cursor:pointer}
.dqa-card .go[disabled]{opacity:.6;cursor:progress}
.dqa-card .err{margin:0;font-size:13px;color:var(--err,#ff9b9e)}.dqa-card .err:empty{display:none}
.dqa-card .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
@media (prefers-reduced-motion:reduce){#dqa-panel,#dqa-launch{transition:none}.dqa-dots i{animation:none;opacity:.7}}
`;
  const style = document.createElement('style');
  style.id = 'dqa-style';
  style.textContent = css;
  document.head.appendChild(style);

  const icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.6-5.1A8.5 8.5 0 1 1 21 12z"/><path d="M8.5 11h.01M12 11h.01M15.5 11h.01"/></svg>';
  const launch = document.createElement('button');
  launch.type = 'button';
  launch.id = 'dqa-launch';
  launch.setAttribute('aria-haspopup', 'dialog');
  launch.setAttribute('aria-controls', 'dqa-panel');
  launch.innerHTML = icon + bi('Ask us', 'Fragen Sie uns');

  const panel = document.createElement('div');
  panel.id = 'dqa-panel';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-modal', 'false');
  panel.setAttribute('aria-labelledby', 'dqa-title');
  panel.innerHTML = `
<div class="dqa-head"><div style="flex:1"><b id="dqa-title">${bi('Deep Quantum Science assistant', 'Assistent von Deep Quantum Science')}</b>
<small>${bi('Answers from our website · a person replies to contact requests', 'Antworten aus unserer Website · Kontaktanfragen beantwortet ein Mensch')}</small></div>
<button type="button" class="dqa-x" id="dqa-close"><span class="sr">${bi('Close', 'Schließen')}</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
<div class="dqa-log" id="dqa-log" role="log" aria-live="polite"></div>
<form class="dqa-form" id="dqa-form"><label class="sr" for="dqa-input">${bi('Your question', 'Ihre Frage')}</label>
<textarea id="dqa-input" rows="1" maxlength="600" autocomplete="off"></textarea>
<button class="dqa-send" id="dqa-send" type="submit"><span class="sr">${bi('Send', 'Senden')}</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form>`;

  function mount() {
    document.body.appendChild(launch);
    document.body.appendChild(panel);
    const $ = (id) => document.getElementById(id);
    const log = $('dqa-log'), input = $('dqa-input'), form = $('dqa-form'), send = $('dqa-send');
    const placeholder = () => { input.placeholder = T('Ask a question…', 'Stellen Sie eine Frage …'); launch.setAttribute('aria-label', T('Open the assistant', 'Assistent öffnen')); };
    placeholder();
    new MutationObserver(placeholder).observe(root, { attributes: true, attributeFilter: ['data-lang'] });

    // Safe Markdown: escape everything, then allow links (https only), bold and simple lists.
    function md(text) {
      const lines = esc(text).split('\n');
      let html = '', list = false, para = [];
      const inline = (s) => s
        .replace(/\[([^\]]{1,120})\]\((https:\/\/[^\s)]{1,300})\)/g, (_, t, u) => `<a href="${u}"${u.startsWith('https://deep-quantum-science.com') ? '' : ' target="_blank" rel="noopener"'}>${t}</a>`)
        .replace(/(^|[\s(])(https:\/\/deep-quantum-science\.com[^\s<)]*)/g, '$1<a href="$2">$2</a>')
        .replace(/\*\*([^*]{1,200})\*\*/g, '<b>$1</b>');
      const flush = () => { if (para.length) { html += '<p>' + inline(para.join('<br>')) + '</p>'; para = []; } };
      for (const l of lines) {
        const m = l.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)/);
        if (m) { flush(); if (!list) { html += '<ul>'; list = true; } html += '<li>' + inline(m[1]) + '</li>'; continue; }
        if (list) { html += '</ul>'; list = false; }
        if (!l.trim()) flush(); else para.push(l);
      }
      flush(); if (list) html += '</ul>';
      return html;
    }

    function bubble(role, text) {
      const div = document.createElement('div');
      div.className = 'dqa-msg ' + (role === 'user' ? 'dqa-me' : 'dqa-bot');
      if (role === 'user') div.textContent = text; else div.innerHTML = md(text);
      log.appendChild(div);
      log.scrollTop = log.scrollHeight;
      return div;
    }

    function intro() {
      const hello = document.createElement('div');
      hello.className = 'dqa-msg dqa-bot';
      hello.innerHTML = '<p>' + bi('Hello! I can tell you about our consulting services, DeepQ Manuscript and the free arXiv digest, and help you contact us. Ask in any language.',
        'Hallo! Ich informiere Sie über unsere Beratung, DeepQ Manuscript und den kostenlosen arXiv-Überblick und helfe Ihnen, uns zu kontaktieren. Fragen Sie in jeder Sprache.') + '</p>';
      log.appendChild(hello);
      const chips = document.createElement('div');
      chips.className = 'dqa-chips';
      chips.id = 'dqa-chips';
      [['What services do you offer?', 'Welche Leistungen bieten Sie an?'],
       ['How does the DeepQ Manuscript trial work?', 'Wie funktioniert die Testversion von DeepQ Manuscript?'],
       ['What is the free arXiv digest?', 'Was ist der kostenlose arXiv-Überblick?'],
       ['I would like to start a project', 'Ich möchte ein Projekt starten']].forEach(([en, d]) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'dqa-chip'; b.innerHTML = bi(esc(en), esc(d));
        b.addEventListener('click', () => ask(de() ? d : en));
        chips.appendChild(b);
      });
      log.appendChild(chips);
      const note = document.createElement('p');
      note.className = 'dqa-note';
      note.innerHTML = bi('Answers are written by an AI model run by Cloudflare and can be wrong. Please do not share sensitive data. <a href="/datenschutz#assistant">Privacy</a>',
        'Antworten schreibt ein KI-Modell, betrieben von Cloudflare; sie können Fehler enthalten. Bitte teilen Sie keine sensiblen Daten. <a href="/datenschutz#assistent">Datenschutz</a>');
      log.appendChild(note);
    }

    function render() {
      log.replaceChildren();
      intro();
      state.messages.forEach((m) => { bubble(m.role, m.content); if (m.contact) contactCard(m.contact, true); });
    }

    function typing() {
      const d = document.createElement('div');
      d.className = 'dqa-msg dqa-bot';
      d.innerHTML = '<span class="dqa-dots" aria-label="…"><i></i><i></i><i></i></span>';
      log.appendChild(d); log.scrollTop = log.scrollHeight;
      return d;
    }

    let busy = false;
    async function ask(q) {
      q = (q || '').trim();
      if (!q || busy) return;
      busy = true; send.disabled = true;
      const chips = document.getElementById('dqa-chips'); if (chips) chips.remove();
      const history = state.messages.map(({ role, content }) => ({ role, content }));
      state.messages.push({ role: 'user', content: q }); save();
      bubble('user', q);
      input.value = ''; grow();
      const dots = typing();
      let answer, contact = null;
      try {
        const r = await fetch('/api/assistant', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: q, history, lang: root.dataset.lang }) });
        const d = await r.json().catch(() => ({}));
        if (r.status === 429) answer = T('You have asked many questions in a short time. Please wait a little, or write to us with the [contact form](/#kontakt).', 'Sie haben in kurzer Zeit viele Fragen gestellt. Bitte warten Sie etwas oder schreiben Sie uns über das [Kontaktformular](/#kontakt).');
        else if (d.ok) { answer = d.answer; contact = d.contact || null; }
        else answer = T('Sorry, something went wrong. Please try again, or write to deepqscience@gmail.com.', 'Entschuldigung, etwas ist schiefgelaufen. Bitte versuchen Sie es erneut oder schreiben Sie an deepqscience@gmail.com.');
      } catch (e) {
        answer = T('The connection failed. Please check your network and try again.', 'Die Verbindung ist fehlgeschlagen. Bitte prüfen Sie Ihr Netz und versuchen Sie es erneut.');
      }
      dots.remove();
      bubble('assistant', answer.replace(/\]\(\/#/g, '](https://deep-quantum-science.com/#'));
      state.messages.push({ role: 'assistant', content: answer, contact }); save();
      if (contact) contactCard(contact, false);
      busy = false; send.disabled = false;
      input.focus();
    }

    // Pre-filled contact form; the visitor checks it and sends it through /api/contact.
    function contactCard(summary, restored) {
      const card = document.createElement('form');
      card.className = 'dqa-card';
      card.noValidate = true;
      const t0 = Date.now();
      card.innerHTML = `<b>${bi('Send this request to Dr. Kenmoe', 'Diese Anfrage an Dr. Kenmoe senden')}</b>
<label>${bi('Your name', 'Ihr Name')}<input type="text" name="name" autocomplete="name" maxlength="100" required></label>
<label>${bi('Your email', 'Ihre E-Mail')}<input type="email" name="email" autocomplete="email" maxlength="254" required></label>
<label>${bi('Your request (you can edit it)', 'Ihre Anfrage (änderbar)')}<textarea name="message" maxlength="5000" required></textarea></label>
<div class="hp" aria-hidden="true"><input type="text" name="website" tabindex="-1" autocomplete="off"></div>
<label class="ck"><input type="checkbox" name="consent" required><span>${bi('I agree that my details are used to answer my request, as described in the <a href="/datenschutz">privacy policy</a>.', 'Ich bin einverstanden, dass meine Angaben zur Beantwortung meiner Anfrage verwendet werden, wie in der <a href="/datenschutz">Datenschutzerklärung</a> beschrieben.')}</span></label>
<p class="err" aria-live="polite"></p>
<button class="go" type="submit">${bi('Send request', 'Anfrage senden')}</button>`;
      card.querySelector('textarea').value = summary;
      const err = card.querySelector('.err'), go = card.querySelector('.go');
      card.addEventListener('submit', async (e) => {
        e.preventDefault();
        const f = Object.fromEntries(new FormData(card));
        const fail = (en, d) => { err.innerHTML = bi(en, d); };
        if ((f.name || '').trim().length < 2) return fail('Please enter your name.', 'Bitte geben Sie Ihren Namen ein.');
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test((f.email || '').trim())) return fail('Please enter a valid email address.', 'Bitte geben Sie eine gültige E-Mail-Adresse ein.');
        if ((f.message || '').trim().length < 10) return fail('Please describe your request in at least 10 characters.', 'Bitte beschreiben Sie Ihr Anliegen in mindestens 10 Zeichen.');
        if (!card.querySelector('[name=consent]').checked) return fail('Please agree to the privacy policy so we can answer you.', 'Bitte stimmen Sie der Datenschutzerklärung zu, damit wir antworten können.');
        err.textContent = ''; go.disabled = true;
        try {
          const body = { topic: 'project', name: f.name, email: f.email, org: '', message: f.message + '\n\n(sent from the website assistant)', consent: true, website: f.website || '', t: t0, lang: root.dataset.lang };
          const r = await fetch('/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
          const d = await r.json().catch(() => ({}));
          if (r.ok && d.ok) {
            const done = document.createElement('div');
            done.className = 'dqa-msg dqa-bot';
            done.innerHTML = '<p>' + bi('Thank you, ' + esc(f.name.trim()) + '. Your request has been sent. Dr. Kenmoe will reply to <b>' + esc(f.email.trim()) + '</b> within two working days.',
              'Vielen Dank, ' + esc(f.name.trim()) + '. Ihre Anfrage wurde gesendet. Dr. Kenmoe antwortet an <b>' + esc(f.email.trim()) + '</b> innerhalb von zwei Werktagen.') + '</p>';
            card.replaceWith(done);
            const last = state.messages[state.messages.length - 1]; if (last && last.contact) { last.contact = null; save(); }
          } else if (r.status === 429) fail('Too many messages in a short time. Please try again in an hour.', 'Zu viele Nachrichten in kurzer Zeit. Bitte versuchen Sie es in einer Stunde erneut.');
          else fail('Sending failed. Please write to deepqscience@gmail.com.', 'Senden fehlgeschlagen. Bitte schreiben Sie an deepqscience@gmail.com.');
        } catch (x) { fail('Sending failed. Please write to deepqscience@gmail.com.', 'Senden fehlgeschlagen. Bitte schreiben Sie an deepqscience@gmail.com.'); }
        go.disabled = false;
      });
      log.appendChild(card);
      if (!restored) { log.scrollTop = log.scrollHeight; }
    }

    // the field grows with its text through CSS field-sizing; this script only stands in where that is not supported yet
    const sizes = window.CSS && CSS.supports && CSS.supports('field-sizing', 'content');
    function grow() { if (sizes) return; input.style.height = 'auto'; input.style.height = Math.min(input.scrollHeight, 120) + 'px'; }
    input.addEventListener('input', grow);
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); ask(input.value); } });
    form.addEventListener('submit', (e) => { e.preventDefault(); ask(input.value); });

    function open() {
      state.open = true; save();
      panel.hidden = false; launch.hidden = true;
      if (!log.childElementCount) render();
      if (!reduce) { panel.classList.add('closing'); requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.remove('closing'))); }
      log.scrollTop = log.scrollHeight;
      input.focus();
    }
    function close() {
      state.open = false; save();
      const done = () => { panel.hidden = true; panel.classList.remove('closing'); launch.hidden = false; launch.focus(); };
      if (reduce) return done();
      panel.classList.add('closing');
      setTimeout(done, 180);
    }
    launch.addEventListener('click', open);
    $('dqa-close').addEventListener('click', close);
    panel.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
    if (state.open && innerWidth > 520) open();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
