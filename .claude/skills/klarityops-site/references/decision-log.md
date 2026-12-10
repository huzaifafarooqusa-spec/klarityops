# Decision log

Newest rule wins. Each entry: date, decision, why, commit. Entries marked
"Superseded" are history only: do not apply them.

## Current rules at a glance (9 Dec 2026)

| Area | Current rule | Since |
|---|---|---|
| Audience | Founder led ecommerce, $10M to $100M+ | 30 Nov, c384941 (plus sign 1 Dec, e345af8) |
| Hero | "What got you to $10M won't get you to $100M+." | 30 Nov |
| Offers | Free Loom, Deep check $1K, 30 Day Founder Freedom Build $10K, Retainer $2.5K/mo | 30 Nov |
| Method | Klarity, Kontrol, Kompounding | 21 Nov, names fixed 30 Nov |
| Guarantees | Day 7 plan refund, live by day 30; pricing block and FAQ only | 21 Nov, 30 Nov |
| Main action | Book a free 20 min call, opens `book.html` | 1 Dec, cbb79b9 |
| Big client | "a 9 figure DTC brand", unnamed, no screens | 8 Dec, 1c1986b |
| Fonts | Static Cabinet Grotesk and Satoshi, self hosted | 30 Nov, 596340c |
| Look | Flat, three radii, one yellow moment per section | 30 Nov, 053b974 and 0b476db |
| Copy | No hyphens, no "!", no emoji, banned word list | 30 Nov, 5d23eb8 |
| Edit path | Edit the repo directly; generator is stale | 8 Dec onward |

## Positioning and audience

- **Mar to Aug 2026** (early site, single `index.html`): see the early era
  section below.
- **30 Oct 2026, 87298f0. Rebrand launch.** Blue and yellow brand replaces the
  old cream and orange "KO." brand. Why: the owner rejected the earlier looks
  as "AI looking" and wanted the scannable card layout with real product
  footage.
- **4 Nov, 61594d4. Homepage in 7 blocks.** One button, three pricing tiers,
  the Klarity Method, designed case covers; detail moved to new pages (Asana,
  ClickUp, case studies, roadmap, team, FAQ); shared CSS and JS moved to
  `assets/`. Why: an outside website review said the page tried to do too
  much.
- **21 Nov, 04a179d. Founder in the middle, $5M to $25M DTC.** Hero "Your
  brand shouldn't need you in every conversation." Why: the owner said the
  site sold small pains instead of money and time. Superseded.
- **23 Nov, d7d1242. Upmarket to $20M to $100M.** Fit section, revenue bands,
  claim set (6+ years, 35+ brands, 4x Asana certified), proof row. Why: a
  "Hormozi way" site review: price and audience too low for the proof.
  Superseded.
- **30 Nov, c384941. Brand Book v0.2.** Founder led ecommerce $10M to $100M,
  new tagline and offers, the 3K method, brand devices, flat navy CTA, no
  gradients or glows, local fonts, 404 page, new link preview. Why: the owner
  made the Brand Book the only source for copy and visuals. Current.
- **1 Dec, e345af8.** "$100M" becomes "$100M+" in display copy; form revenue
  ranges unchanged.
- **7 Dec (rule, no commit).** Websites lead with the visitor's problem and
  the answer, never the founder's story; sell outcomes, not tools.

## Offers and prices (newest last)

1. Free 20 Min Fit Call plus a $1,500 audit (Sep to Oct). Superseded.
2. Free kits, $750 Ops X-Ray, The 30 Day Brand OS $6,500, Ops Partner $2K/mo (21 Nov). Superseded.
3. Free 5 Min Loom added as the free rung and hero second button (21 Nov, 56f8adf). Kept as "Free Loom".
4. Launch Leak Loom, Ops X-Ray $1,000, 30 Day Launch OS $9,500, Ops Partner $2,500/mo (23 Nov, d7d1242). Superseded.
5. Free Loom, Deep check $1,000 deducted from the build, The 30 Day Founder Freedom Build $10,000 AI included, Retainer $2,500/mo (30 Nov, c384941). **Current.** Old offer names map through `OFFER_ALIASES` so saved links work.
- Guarantees: a third "80% weekly active by day 60" guarantee was drafted on 21 Nov and dropped. "Guarantee" was overused, so since 21 Nov (0d6ec0c) it appears only in the pricing block and FAQ.
- The "20+ hours of your week back" promise stays off the site until tested with real clients.

## Problem section history (read before redesigning it)

| Date | Commit | Version | Owner reaction |
|---|---|---|---|
| Sep | (pre launch) | Dark section, animated notification feed, self check that pre fills the booking form | Replaced in the reposition |
| 21 Nov | 04a179d | Nine notification cards | Too much to take in |
| 21 Nov | 56f8adf | Phone feed plus three rows (time, money, team) | Wanted nine pains, boxes felt heavy |
| 21 Nov | 368b376 | Phone feed plus three groups of three short lines | Rejected |
| 21 Nov | 0d6ec0c | Phone home screen with nine app icons and red badges | Rejected: these are symptoms, not pain points |
| 21 Nov | cccc619 | Three big pain points in editorial rows, symptoms as supporting lines | Kept the idea |
| 21 Nov | 08038f7 | Animated SVG diagram per pain point, no numbers | |
| 30 Nov | 38d739f | Four short cards | **Current** |

Lessons: pain points, not symptoms; short; few boxes; no phone gimmicks.

## Design decisions

- **Sep 2026 (rebrand work, live 30 Oct).** Klarity Blue `#2F5BFF`, navy `#0A1A3F`, highlighter yellow `#FFE14D` on white; Cabinet Grotesk and Satoshi; K logo with a yellow check. Rejected before it: cream, bronze and Outfit (the original), and an editorial cream, orange and mono label version. Both read as "AI made".
- **Sep to Oct.** Raw screen recordings were "not professional grade": replaced with produced films (Film A motion design hero, Film B real build walkthrough). Website films: muted loops, no logo, no music.
- **30 Oct, 4fb1bf9.** Film B rebuilt from live client screenshots with names blurred, desktop and phone cuts. Later (8 Dec) all real client screens were replaced with demo workspace stills.
- **Mobile is its own design** (Sep, kept since): centred hero with a 4:5 film, swipe carousels, sticky bottom bar, logo strip desktop only. Mobile pass 21 Nov (dff9291): hero order, compact pain points, kits list, plain chips.
- **21 Nov, 0d6ec0c.** No dots and no pill shapes: check mark icons for labels, plain text for trust rows and tags. Owner said pills and dots look AI made.
- **21 Nov, fb2e02a.** Builds pages got live dashboard tabs and richer screens; booking became a one step form; footer links to the founder portfolio.
- **23 Nov, d0cabc7.** Hero facts on one line.
- **25 Nov, e4de85e, d504001, c2871d0.** Two client names anonymised; heard lines, beliefs, founder story, training block, case notes added; beliefs got animated scenes, numbers, supporting lines and a closing line. Beliefs later moved to Team (1 Dec).
- **30 Nov, 596340c.** Back to static fonts: the variable files rendered wider than the approved designs.
- **30 Nov, a6347a8.** Looser headline tracking and line height: headlines were too tight to read.
- **30 Nov, 5d23eb8.** No hyphens in visible copy, same words. Owner reads hyphens as AI made and cramped. Form values, URLs and tracking names unchanged.
- **30 Nov, adff3d9 and 487f2e6.** Structure modelled on a peer ops agency site: grouped nav, free tools hub with five browser only tools, case study pages, booking page with the NeetoCal embed, gated scorecard Sheet. Skipped on purpose: live data indexes and a blog, because there is no real data or posts to show.
- **30 Nov, 38d739f.** Case pages reuse the case modal look in the order company, problem, what we did, what changed, evidence.
- **30 Nov, f8ebca2.** No fixed kit count in the kit form title, button and thanks.
- **30 Nov, 053b974.** Polish: no button glow, lighter shadows, three corner sizes instead of ten, even section spacing.
- **30 Nov, 0b476db.** One yellow moment in every section that had none. Copy unchanged.
- **1 Dec, d9cbfd2, cbb79b9, 22073bf, 5a0c39e, 2e7d9ac.** Book page: calendar at the top and full width so NeetoCal shows dates and times beside details; every call button opens `book.html` instead of the popup; new NeetoCal discovery call embed URL because the old one refused framing; round face photos; open in new tab fallback. "No slides" lines removed ("20 minutes, with the people who build it.").
- **1 Dec, 548e11f.** Guide landing page (tablet slideshow, three field form, thank you page); homepage trimmed (fit box to FAQ, beliefs to Team); case covers restored to the earlier designs.
- **1 Dec, 94db4a7.** Hero: floating badge and two review cards; client names on testimonials.
- **9 Dec, 966c301 and 10ba1b7.** Inbox Sweep pages: product page in pure HTML and CSS mockups and inline SVG icon instead of PNG screenshots, built from the site's own classes; forms with alerts, aria and length limits matching the database.

## Claims and client names

- **Sep 2026.** Claims trimmed to what the portfolio can back: no "50+ brands", "100% five star" or "4+ years"; use 4x Asana certified, case facts as in `SKILL.md`.
- **25 Nov, e4de85e.** Two client names anonymised on the site.
- **8 Dec, 1c1986b.** The big client is "a 9 figure DTC brand" only; the supplements case is removed (page, menus, cards, data; redirect added); the unconfirmed "4 to 1" tool consolidation stat is removed; Builds pages and the Pridola case use demo workspace screens and real client screenshots are deleted.
- **8 Dec, 47c217d.** State that we do not work with dog supplement brands (home FAQ, FAQ page, fit section).

## Tracking and forms

- **8 Nov, 8f42a53.** Real Meta Pixel ID; the Lead event gets time to send before the redirect.
- **21 Nov, 368b376.** Free kits email gated; sign ups save as "Free Template Kit" and fire `CompleteRegistration` to seed ad audiences.
- **21 Nov, 56f8adf.** "Free Loom" skips NeetoCal and shows a thank you with delivery within 2 working days.
- **30 Nov, adff3d9.** Sticky booking bar guarded so pages without a hero button row (404) do not throw.
- Booking backends (Supabase leads, Apps Script Sheet mirror, NeetoCal redirect) have stayed the same in logic since the rebrand.

## Known gaps at 9 Dec (not yet fixed)

- "grew past $100M+" still appears on asana, clickup, team, faq, case studies,
  roadmap and index ("operator who ran ops inside a brand that grew past
  $100M+"), and the pricing card says "run ops at $100M+". Both go against
  the 8 Dec "9 figure DTC brand" rule.
- Unused variable font files remain in `assets/fonts`.
- Named testimonials (first name only) on the hero should match quotes the
  client has confirmed.
