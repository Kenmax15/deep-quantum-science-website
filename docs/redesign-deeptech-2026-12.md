# Deep Tech redesign (specification V1.0, 10 December 2026)

## Build
- `python tools/build_site.py` writes the home page and the six new pages from `tools/src/home-source.html`
  (the home page before the redesign: backup and template).
- `python tools/update_chrome.py` gives all other pages the new menu, signature and footer.
- `python tools/build_paper2talk_page.py` rebuilds the Paper2Talk page (it applies the same menu and footer).
- Styles of the new parts: `site/assets/site.css`.

## Page inventory
| URL | Status |
|---|---|
| `/` | rebuilt in the order of the specification |
| `/technologies/` `/products/` `/research/` `/services/` `/company/` `/investors/` | new |
| `/manuscript` `/paper2talk` `/arxiv-digest` `/blog/` and articles, `/impressum` `/datenschutz` `/terms` `/404` | unchanged content, new menu and footer |
| Contact | `/#kontakt` (existing form, new topic "Investment or partnership"; `/?topic=partnership#kontakt` preselects it) |

No URL was removed, so no 301 is needed. Former sections of the home page moved to their own pages; old links
to them are forwarded by the home page:
`#leistungen` → `/services/`, `#ansatz` → `/services/#approach`, `#zielgruppen` → `/services/#who`,
`#ablauf` → `/services/#process`, `#werkzeuge` → `/products/`, `#ueber` → `/company/#founder`,
`#publikationen` → `/research/#publications`, `#wissen` → `/blog/`.

## Tests (local Cloudflare Pages runtime, 10 December 2026)
- 15 pages: HTTP 200, no script errors, exactly one H1, unique title and description, canonical URL.
- 40 internal links and anchors: none dead.
- English and German complete: no text of the other language visible in either mode.
- No horizontal overflow at 360, 768 and 1440 px.
- Contrast: every text meets WCAG AA in the light and dark themes (home and the six new pages).
- Images: all have alt text. Mobile menu, keyboard focus and language switch as before.
- Payment, licence keys and downloads were not changed (checked with `/api/config?check=1`).

## Deploy and roll back
- Deploy: merge the branch into `main`; Cloudflare Pages publishes in about a minute.
- Roll back: Cloudflare → Workers & Pages → project → Deployments → the previous production deployment →
  "Rollback to this deployment" (instant), or revert the merge commit on GitHub.

## Open points for the founder
- Portrait photo for the Founder section (the logo is shown until then).
- Doctorate (university, year), teaching and programming experience: only what the site already stated is shown.
- Authenticode signature of the Windows installers (P2), and no wording that asks users to bypass SmartScreen.
- Legal review of the new pages; EXIST eligibility before any change of legal form.
- The palette of the specification (#152321, #B87959, #F0E5D3, #C6CEC8) is not applied yet, by choice.
