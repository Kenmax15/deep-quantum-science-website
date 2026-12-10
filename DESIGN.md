---
name: Deep Quantum Science
description: Research-driven deep tech from Regensburg. A night-blue lab notebook, flat and exact.
colors:
  night: "#0b0724"
  navy: "#0e082c"
  panel: "#150e3b"
  rule: "#2a2360"
  text: "#ecf5f3"
  text-2: "#cfd3e6"
  muted: "#aaa6cc"
  mint: "#92ffd8"
  mint-hover: "#5fe0bd"
  teal: "#26a58e"
  mint-ink: "#062a24"
  field-line: "#6b65a6"
  error: "#ff9b9e"
  light-night: "#eceff7"
  light-navy: "#f8f9fc"
  light-panel: "#ffffff"
  light-rule: "#d8dbeb"
  light-text: "#15113a"
  light-text-2: "#34375a"
  light-muted: "#585676"
  light-mint: "#0a7462"
  light-button: "#0c7d69"
  light-button-hover: "#0b7262"
  light-error: "#b4232a"
typography:
  display:
    fontFamily: "Alegreya, Georgia, 'Times New Roman', serif"
    fontSize: "clamp(42px, 5vw + 1rem, 80px)"
    fontWeight: 500
    lineHeight: 1.05
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Alegreya, Georgia, 'Times New Roman', serif"
    fontSize: "clamp(34px, 3.4vw + 1rem, 54px)"
    fontWeight: 500
    lineHeight: 1.08
  title:
    fontFamily: "Alegreya, Georgia, 'Times New Roman', serif"
    fontSize: "clamp(24px, 2vw + 1rem, 32px)"
    fontWeight: 600
    lineHeight: 1.15
  body:
    fontFamily: "'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif"
    fontSize: "clamp(15px, 1rem, 17px)"
    fontWeight: 400
    lineHeight: 1.65
  lead:
    fontFamily: "'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif"
    fontSize: "clamp(18px, 1.25rem, 21px)"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "'IBM Plex Mono', ui-monospace, Consolas, monospace"
    fontSize: "clamp(12px, .75rem, 13px)"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "0.14em"
rounded:
  sm: "8px"
  field: "12px"
  card: "16px"
  panel: "22px"
  pill: "999px"
spacing:
  gutter-mobile: "16px"
  gutter: "32px"
  wrap: "1180px"
components:
  button-primary:
    backgroundColor: "{colors.mint}"
    textColor: "{colors.mint-ink}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "46px"
  button-primary-hover:
    backgroundColor: "{colors.mint-hover}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.text}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "46px"
  field:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.text}"
    rounded: "{rounded.field}"
    padding: "11px 14px"
  card:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.card}"
---

# Design System: Deep Quantum Science

## Overview

**Creative North Star: "The Lab Notebook, at night"**

The site reads like a physicist's notebook kept after dark: a deep blue page, hairline rules instead of boxes, serif headings with the authority of a printed paper, and one living element, the wave of points in the home hero. Everything else stays still and flat. Sections are left-aligned and often asymmetric (text column plus a narrower column), and the content carries the page: publications, products with honest status, services.

The sober pass (December 2026) removed every glow, gradient, frosted blur and drop shadow on content. What is left is colour, type and rules. Depth comes from the step between the night ground and the panel surface, not from light effects.

**Key Characteristics:**
- Dark by default, with a full light theme (system preference or the theme button).
- One accent: mint on night (dark), deep teal on pale grey (light).
- Hairline rules (1px, `rule`) separate items; cards are rare.
- Bilingual English/German: every string exists twice, `<span class="en">` and `<span class="de">`.
- Motion is small and purposeful (the hero wave, the product rail, the nav line) and stops with reduced motion.

## Colors

A narrow palette: two near-black blues, one raised surface, one mint accent, lavender greys for secondary text.

### Primary
- **Logo Mint** (#92ffd8 dark / #0a7462 text, #0c7d69 buttons in light): the only accent. Primary buttons, links in emphasis, the `.mint` word in headlines, the active nav line, focus rings, status "Available".
- **Logo Teal** (#26a58e / #1fa088): text selection and the low end of the wave colours.

### Neutral
- **Night** (#0b0724 / #eceff7): hero, nav and contact ground.
- **Navy** (#0e082c / #f8f9fc): page background and form fields.
- **Panel** (#150e3b / #ffffff): the one raised surface (product cards, offers, consent and assistant panels).
- **Rule** (#2a2360 / #d8dbeb): every hairline and the default border.
- **Text** (#ecf5f3 / #15113a), **Text 2** (#cfd3e6 / #34375a) for leads and body copy in sections, **Muted** (#aaa6cc / #585676) for meta lines, captions and labels of lesser weight.
- **Error** (#ff9b9e / #b4232a): form errors, always with a text message next to the field.

### Named Rules
**The One Accent Rule.** Mint is the only colour that is not a blue-grey. It marks what you can act on or what matters most, never decoration.

**The Flat Colour Rule.** No gradients, glows or gradient text. Emphasis comes from colour, weight or size.

All colours live as CSS variables in `tools/src/home-source.html` (`:root`, with the light overrides under `prefers-color-scheme` and `[data-theme="light"]`). Components use the variables, never raw hex.

## Typography

**Display Font:** Alegreya (with Georgia, Times New Roman), self-hosted, 500–600 and italic 500.
**Body Font:** IBM Plex Sans (with Segoe UI, system-ui), self-hosted, 400–600.
**Label/Mono Font:** IBM Plex Mono 400/500, for labels, code, arXiv identifiers and data.

**Character:** a scholarly serif for statements and a precise, neutral sans for reading; the mono voice signals measurement and code.

### Hierarchy
- **Display** (500, `--step-4` = clamp 42–80px, 1.05): one h1 per page. The italic mint phrase in the home h1 is the one place where the italic display is used for emphasis.
- **Headline** (500, `--step-3` = clamp 34–54px, 1.08): section h2.
- **Title** (600, `--step-2` = clamp 24–32px, or `--step-1` 18–21px for compact cards): h3 of cards, products, services.
- **Lead** (400, `--step-1`, 1.6, `text-2`): the paragraph under a page or section heading, max 60ch.
- **Body** (400, `--step-0` = 15–17px, 1.65): running text, max 65–75ch.
- **Label** (500 mono, `--step--1` = 12–13px, letter-spacing .14em, uppercase, mint): the short label above a page heading.

### Named Rules
**The Twelve Pixel Floor.** No text below 12px, including tags such as "Preprint".

**The Balanced Heading Rule.** Headings use `text-wrap: balance`; heading levels never skip (h1 → h2 → h3).

## Layout

One container, `--wrap` 1180px, with 16px side padding on phones and 32px from 700px. Sections (`.block`) stack with generous vertical space and are separated by 1px rules. Content sits left-aligned; two-column sections pair a text column with a narrower one, and collapse to one column under 860px.

Breakpoints in use: 400px (compact brand), 620/720px (single-column grids), 860px (hero wave hidden, two-column sections collapse), 980/1100px (four- and three-column grids go to two), 1180px (the menu becomes a drawer behind a button), 1600px (the signature under the logo appears; below it the full menu needs the room).

No page may scroll sideways at any width from 360px to 1920px.

## Elevation & Depth

Flat by default. Depth is tonal: the panel surface sits one step above the night or navy ground, and a 1px rule draws the edge. Content never carries a shadow.

### Shadow Vocabulary
Only floating interface layers that sit above the page get a soft, offset shadow:
- **Floating button** (`0 2px 6px rgba(0,0,0,.18)`): the "Ask us" assistant button.
- **Floating panel** (`0 8px 24px -8px rgba(0,0,0,.35)`): the assistant panel.
- **Banner** (`0 4px 14px -6px rgba(0,0,0,.3)`): the consent banner.
- **Drawer** (`0 24px 40px -24px rgba(0,0,0,.45)`): the mobile menu.

### Named Rules
**The No Glow Rule.** No coloured halos, no zero-offset shadows, no backdrop blur.

## Shapes

Round where you press, square where you read. Buttons, toggles and the language switch are pills (999px). Form fields use 12px corners, cards and pictures 14–16px, large panels and the portrait 22px. Lists, tables, service and axis grids use no boxes at all: 1px rules between items and columns.

## Components

### Buttons
- **Shape:** pill (999px), min-height 46px, padding 0 22px, 600 15px Plex Sans; an arrow `→` may follow the label.
- **Primary:** mint background, mint-ink text (light: #0c7d69 with white text).
- **Hover / Focus:** hover shifts to the darker mint (#5fe0bd / #0b7262), no lift and no shadow; press scales to .98; focus shows the 2px mint ring with 3px offset.
- **Ghost:** transparent with a 1px rule border and text colour.

### Cards / Containers
- **Corner Style:** 16px (product cards), 22px (offers, portrait).
- **Background:** panel.
- **Shadow Strategy:** none.
- **Border:** 1px rule.
- **Use:** only where the item is a destination (a product, an offer). Everything else is a ruled list or grid.

### Inputs / Fields
- **Style:** navy background, 1px `field-line` border, 12px corners, 16px text (no zoom on phones).
- **Focus:** 2px mint outline, border hidden.
- **Error:** message in `error` colour directly under the field; the field gets `aria-invalid`.
- **Labels:** always visible above the field. Read-only result fields (the licence key) are named with `aria-labelledby`.

### Navigation
- Sticky night bar, 68px, 1px rule below. Seven links in Plex Sans; the current page gets text colour and a 2px mint line under it; a mint line glides under the hovered link on desktop.
- Theme button and EN/DE switch, then the primary "Contact" button.
- Under 1180px the links move into a drawer opened by a 44px menu button.
- A "Skip to content" link is the first focusable element of every page.

### Product status
Every product shows an honest status: **Available** (mint), **In development**, **Concept & R&D**. A product that does not exist yet is never presented as available.

### Hero wave (signature)
A canvas of points forming a two-source interference wave, on the right half of the home hero only (hidden under 860px). It pauses when off-screen or when the tab is hidden, and draws one still frame with reduced motion.

## Do's and Don'ts

### Do:
- **Do** use the CSS variables for every colour, both themes included.
- **Do** separate items with 1px `rule` lines before reaching for a card.
- **Do** write every visible string in English and German.
- **Do** keep body text at 15–17px and leads at max 60ch.
- **Do** edit styles in `tools/src/home-source.html`, `site/assets/sober.css` or `site/assets/site.css`, then run `tools/build_css.py` and `tools/build_site.py`; never edit `site/assets/base.css` by hand.

### Don't:
- **Don't** use gradients, gradient text, glows, frosted blur or shadows on content.
- **Don't** add a second accent colour.
- **Don't** set text below 12px or skip heading levels.
- **Don't** present future products (Math Debugger, Physics Compiler, Quantum Studio, Discovery Engine) as available, or add team members, partners, funding or figures that are not verified.
- **Don't** let anything scroll sideways at 360px.
