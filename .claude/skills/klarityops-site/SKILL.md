---
name: klarityops-site
description: Rules and past decisions for the KlarityOps website (this repo, deployed to klarityops.com). Use before you change, add, restyle, review or write copy for any page, section, form, tool, case study, booking flow or asset of the KlarityOps site, and when someone asks why the site looks or reads the way it does. Covers brand colours, fonts, devices, copy rules, client naming, offers and prices, section by section decisions, what was tried and rejected, and how to edit and deploy safely.
---

# KlarityOps website

Static HTML site. `main` auto deploys to klarityops.com on Vercel. The repo is
public. Read this file fully before editing; open the references when you touch
the area they cover.

- `references/design-system.md`: colours, type, spacing, radii, shadows, motion, brand devices, mobile rules.
- `references/sections.md`: every page and every homepage section, what it says now and why.
- `references/decision-log.md`: every decision with date and commit, including what was reversed.
- `references/commit-history.md`: all commits in order with the reason for each.

## 1. Edit and deploy

1. Edit the HTML, CSS and JS in this repo directly. The old local generator
   (`site-src/build.py` outside the repo) is stale since 8 Dec 2026: a rebuild
   and rsync would bring back removed content and delete the Inbox Sweep
   pages. Do not use it unless it has been brought back in step with the repo.
2. Shared code lives in `assets/css/site.css` and `assets/js/site.js`. The
   Brand Book layer at the end of `site.css` is loaded last on purpose and
   overrides older rules. Add new overrides there, not above it.
3. Work on a branch and open a PR. Anything merged to `main` is live within a
   minute. Push to `main` only when the owner says so.
4. Check desktop and phone (iPhone width, reduced motion) before you ask for a
   merge. Mobile is designed on its own, not as stacked desktop.
5. Never change form field values, JS offer names, Supabase table names,
   webhook URLs, NeetoCal links or tracking event names while editing copy.
   Visible text only.

## 2. Positioning (current, since 30 Nov 2026)

- Audience: founder led ecommerce brands, $10M to $100M+ a year. Founder first.
- Hero line: "What got you to $10M won't get you to $100M+."
- Problem: "You're stuck running the business instead of growing it."
- Promise: day to day operations off the founder's plate, with a system the
  team and AI run. Live in 30 days.
- Sell outcomes (time back, team runs it, live in 30 days), not Asana or
  ClickUp. Tools are named on the Builds pages and in the FAQ only.
- Lead with the visitor's problem. No founder story in any hero. The founder
  block sits lower on the homepage.
- Method, always in this order: Klarity (see it, week 1), Kontrol (run it,
  weeks 2 to 3), Kompounding (improve it, week 4 on).
- Offers and prices, shown on the site:
  - Free Loom, $0, within 2 working days
  - Deep check, $1,000, deducted from the build
  - The 30 Day Founder Freedom Build, $10,000 fixed, AI included
  - Retainer, $2,500 a month
- Guarantees: plan or refund by day 7, live by day 30. Mention them in the
  pricing guarantee block and the FAQ only. Elsewhere say "Live in 30 days" and
  "Fixed price".
- One main action everywhere: "Book a free 20 min call", which opens
  `book.html`. Second action: "Get your free Loom".
- Retired names, never use: Launch Leak Loom, Ops X-Ray, Launch OS, 30 Day
  Brand OS, Ops Partner, Free Systems Audit, Free 20 Min Fit Call.
- We do not work with dog supplement brands. Say so in the FAQ and fit note.

## 3. Claims and names

- Clients that may be named: Solawave, Pridola, Black and Black, Simply
  Nootropics, plus the logo strip brands already on the site. Nobody else.
- The big client is always "a 9 figure DTC brand". Never a revenue figure for
  it, never "grew past $100M+", never its name or logo, never its screens.
- Builds pages and templates show demo workspace screens only
  (`assets/shots/demo-*.jpg`). Never label a demo screen "client build".
- Case facts allowed:
  - Solawave: 30 days, 3 teams, 1 operating model. No percentages.
  - Pridola: weekly status meeting retired, 8 team hours returned weekly,
    client reported. No percentages.
  - Black and Black: the founder's own brand from before KlarityOps; say so.
- Credentials allowed: 6+ years, 35+ brands, 4x Asana certified, ClickUp
  certified, ran ops inside a 9 figure DTC brand.
- Not allowed: "20+ hours back" (untested), the "4 to 1 tools" stat, "50+
  brands", "100% five star", "Asana Solutions Partner", composite or anonymous
  quotes, invented data indexes, a blog with no posts.
- Illustrative numbers in visuals get an "Example" or "Demo data" tag.

## 4. Copy rules

- No dashes or hyphens in visible copy. Replace with a space and keep the
  words: "20 min call", "Done for you", "day to day", "founder led".
- No "!", no emoji, sentence case.
- Banned: unlock, seamless, elevate, empower, supercharge, game changer,
  revolutionize, 10x, delve, "let's dive in", "here's the thing".
- No polished "X isn't the problem, it's Y" lines. One dry line per screen.
- Short headline plus a real visual per section. Little body copy.
- "$100M+" with the plus in display copy. Form revenue bands stay as they are.

## 5. Look (details in references/design-system.md)

- White page, `#F5F7FC` on alternate sections. Navy `#0A1A3F` only for anchor
  blocks: closing CTA, results band, beliefs, footer, one featured card.
- Klarity Blue `#2F5BFF` for buttons, labels, links, active states.
- Yellow `#FFE14D` is a marker behind one key phrase (`.hl`), or the yellow
  full stop on navy. Never yellow body text on white. One yellow moment per
  view; every section has exactly one.
- Fonts: Cabinet Grotesk 500/700/800 (display) and Satoshi 400/500/700 (body),
  static self hosted woff2. Never the variable files: they render wider.
- Headline tracking no tighter than -0.01em to -0.02em, line height 1.1 to 1.16.
- Corners: 12, 18 or 24 px only (32 for the closing CTA box).
- Flat: no glows, no shadow under buttons, no decorative gradients or washes.
  Shadows only on floating visuals.
- Rejected looks: cream, bronze or orange palettes, mono uppercase labels,
  grain, gradient text, pill chips, dot markers (use check mark icons), dense
  card grids, loud multi colour palettes, stock or AI looking visuals.
- Visuals are real UI: app windows, scorecards, boards, chat bubbles,
  timelines, diagrams, built in HTML and CSS where possible.

## 6. Forms and tracking (do not break)

- Booking: `book.html` with the NeetoCal discovery call iframe and an open in
  new tab fallback. The intake form saves to Supabase `leads` and the Apps
  Script Sheet mirror, fires Meta `Lead`, then redirects.
- Offer values are canonical through `OFFER_ALIASES` in `site.js`, so old
  saved links still work. "Free Loom" skips NeetoCal and shows a thank you.
- Template kits and guides: one email gate unlocks all kits (localStorage),
  saves as "Free Template Kit", fires `CompleteRegistration`.
- Inbox Sweep pages save to their own Supabase tables; privacy and bye pages
  load no tracking scripts.
- Redirects live in `vercel.json` (removed case pages go to `/case-studies`).

## 7. Before you finish

- Search the changed files for hyphens in visible copy, banned words, "!",
  retired offer names and client names outside the allow list.
- Check one yellow moment per section, no new glows or gradients.
- Phone and desktop screenshots, no console errors, forms not submitted with
  junk data.
- Write a commit message that says what changed and why, so this history
  stays readable.
