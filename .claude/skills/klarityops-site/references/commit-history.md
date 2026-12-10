# Commit history with reasons

Every commit up to 10ba1b7 (9 Dec 2026). Up to Aug 2026 the site was one
`index.html` edited in the GitHub web editor, so the commit messages say
nothing ("index.html", "Update index.html"). For those commits, what changed
was read from the diffs and the reason is **inferred**. From 30 Oct on, the
reasons come from the commit messages and the owner's decisions. The full list
of all commits is in the appendix.

## Part 1. Early site, Mar to Aug 2026 (reasons inferred from diffs)

### Era A. Dark Asana BizOps (13 to 20 Mar)
- Look: very dark ground `#06070f`, indigo `#6366f1`, cyan accents, Manrope and Inter.
- Hero "Scale without the chaos." Tagline "BizOps systems for scaling D2C and e commerce teams". No pricing. Button "Book a Free Call".
- 38a8cb5, d3356d9 (13 Mar): first site uploaded, renamed to `index.html`. Sections: problem, cost of poor execution, what we build in Asana, before and after, a sample case with metrics, form.
- 9a3a504: sample case softened, metrics and strong quote removed. Inferred: avoid claims that could not be backed.
- aacd079: heading width tweak.
- 4089a06 (14 Mar): form posts to a Google Apps Script webhook (Sheet), then redirects to NeetoCal with name and email filled. Tablet and phone CSS. This booking path survives to today.
- 2c1e515: CSS rewrite, hash routing for home and book views.

### Era B. Dark "Independence Sprint" (20 Mar)
- 22861f9: title and CSS prepared for a new offer.
- c50e1a7: full copy rewrite. Hero "Stop being the system. Start running one." Audience $1M to $5M D2C. Comparison table against a fractional COO, "8 reasons", pricing $750 diagnostic, $3,500 sprint, $5,000+ enterprise. Testimonials with names that were likely placeholders.

### Era C. Light teal Tailwind (27 Mar)
- a557720, fd2cb01, bd7e29b: new file uploaded and swapped in. Light theme, teal `#0f766e` and blue `#1d4ed8`. Problem "You haven't built a company. You've built a trap." Case metrics back, placeholder testimonials dropped, three step form wizard, button "Book Free Diagnostic".
- 041ca21: router fix. 0f0e7cb: colour tweaks. aed1bfd: "Taking you to the calendar" screen with a fallback button.
- 0aff50f: cheaper three tier pricing (Clarity Starter, Build, Studio), dark slate sections, animated board mockup, partner badge.
- b80d2b9: 12 item pain grid and a cost section.
- 194e4aa: dark slate reverted, new problem headline "You don't have a team problem. You have a system problem." Side effect: the Sheet webhook URL got cut short, so logging broke until 30 Mar.
- 6e906d4: new hero board mockup and badges.

### Era D. Cream and bronze "Fractional BizOps" (30 Mar to 17 Aug)
- Look: cream `#FBF6EC`, bronze `#B45309`, zinc, Outfit, Inter and Space Mono. This is the look later rejected as "AI looking".
- c25e212 (30 Mar): third rewrite. Hero "Scale your revenue. Stop managing chaos." Audience $5M to $100M+. Button "Book Your Systems Audit". Client logo marquee, named case studies, pricing $0 call, $2.5K to $3K sprint, $7.5K build, custom governance. FAQ schema. Webhook fixed.
- 9dbd287 then 51e5234, dc8e609, 30ba9f4, dd433c3, 1978526, 93176a4, c55383c, 4be35cf, b893ed5, cec9001, f4a2a12, f1c9c57, d3860d0, 2862ece, b319a7e, 976ba59, c099da6, 2fda909, 6d66bd0, 4e7f0b6, fc3d205, 63244ed, 423d6bb: logo files uploaded to the root while the HTML pointed at a `logos/` folder, so they were broken; all deleted the same day.
- edd568d (31 Mar): logos inlined as base64, case cards with before and after visuals, a testimonial block with placeholder names and unbacked stats (50+ brands, 100% five star), three step booking popup that passes offer and source to the Sheet. Its dev notes were visible to visitors.
- d9ebd31: case studies nav and a tabbed case view.
- 4161898: an unused placeholder script pasted in (gone by June).
- 4df8a07 (1 Apr): a 3D experiment (Three.js, GSAP, glass). ef3cd39: removed again; hero "Scale with systems, not founder chaos."; audience "8 to 10 figure D2C brands"; sprint narrowed.
- 1444ed5: dev notes removed, offer dropdown. 1bda54f: footer rewrite. 87e1059 (2 Apr): SEO, canonical, social tags, schema.
- f3e4722 (6 Apr): placeholder testimonials replaced with real five star reviews of the founder. Inferred: credibility; this is the root of the "no invented quotes" rule.
- 53a33d3 (10 May): Microsoft Clarity tag. fadf289: share image, accessibility work, "Trusted by brands on Shopify Plus". 42b2e8b: softened to "Brands we've built for" (claim could not be backed).
- 12a4731 (10 Jun): The Klarity Method appears (Clarity, Control, Compounding), the "40 systems" roadmap, training levels, founder named, prices raised ($7.5K sprint, $25K build, $4.5K/mo).
- 7d4bf3e, 65b0dc9, 840267d, cbf5618, 1555bbb, 94ded3f (11 Jun): a new local file uploaded twice and swapped in. All em dashes removed (first sign of the no dash rule), partner claims removed, team section added, pricing reset to $500 audit, $2K to $2.5K build, $5K/mo retainer, $6K sprint.
- b522bc2, 27705e0 (12 Jun): Clarity tag off and back on, team photos, "Starts with a free 20 min fit call", pricing above testimonials. fbacb79: clickable method explorer and case selector.
- 7ff5bd9 (17 Jun): method renamed Klarity, Kontrol, Kompounding with week ranges. This naming is still used.
- 7b08cbe, c128226, e0685f8, d256f9e (19 Jun): training section and one case removed, three animated case cards, more dash clean up, nav "Build" to "Method".
- c645d69, cabc46a (20 Jun): count up stats, hover zoom, scroll progress bar.
- dc88099, 0c9454f, 845cafa (8 Jul): blank line clean up, one empty commit.
- f5d8a37 (8 Jul, wrong message about fmt.Println): file cut in half by removing duplicate base64 logos; "Trusted by 8 to 10 figure D2C brands"; audit raised to $1,500 plus an AI audit combo.
- ee53d72 (16 Jul): problem icons replaced by animated friction diagrams (Slack, Notion, Asana, ClickUp, "dropped").
- 1050c79 (12 Aug): share image uploaded as PNG while the HTML asked for JPG.
- ac63c29 (17 Aug): leads now saved to Supabase first with the Sheet as a mirror, UTM and click IDs captured, `?book=1&src=` deep links, GA4, Ads and Meta Pixel snippets (still placeholder IDs), Meta Lead event before the NeetoCal redirect. Default offer "Free 20 Min Fit Call".
- ce9c2a4 (17 Aug): real favicon set and logo PNG. Last commit of the old design.

### What the early era taught (still applied)
- Claims must be backed: sample metrics, partner badges, "Shopify Plus", placeholder testimonials and "50+ brands" were all added and then removed.
- Prices and audience moved almost monthly, from $1M to $5M up to 8 to 10 figures. They are now fixed by the Brand Book.
- Dashes were removed as early as June.
- The booking path (form, Sheet or Supabase, NeetoCal) has stayed the same in logic since March.

## Part 2. Rebuilt site, Oct to Dec 2026 (reasons from messages)

| Commit | Date | Change | Why |
|---|---|---|---|
| 87298f0 | 30 Oct | Rebranded site live: blue and yellow, separate phone layout, films, case studies | Owner rejected cream and orange looks as AI made |
| 4fb1bf9 | 30 Oct | Film B from real builds, names blurred | Real work instead of decorative motion |
| 61594d4 | 4 Nov | Homepage in 7 blocks, detail pages, shared assets | Website review: one button, less on the homepage |
| 8f42a53 | 8 Nov | Real Pixel ID, Lead event sends before redirect | Ads tracking was a placeholder |
| 04a179d | 21 Nov | Founder in the middle, $5M to $25M, pricing ladder, free kits | Messaging sold small pains, not time and money |
| 56f8adf | 21 Nov | Simpler problem, team page by stage, free Loom offer | Nine cards too much; low risk first step |
| 368b376 | 21 Nov | Nine lines in three groups; kit email gate | Owner feedback; build ad audiences from kit sign ups |
| 0d6ec0c | 21 Nov | Phone home screen problem, check marks not dots or pills, fewer guarantee mentions | Pills and dots read as AI; "guarantee" overused |
| cccc619 | 21 Nov | Three real pain points | The nine items were symptoms |
| 08038f7 | 21 Nov | Animated diagram per pain point | Visual per message |
| dff9291 | 21 Nov | Mobile pass | Phone designed on its own |
| fb2e02a | 21 Nov | Builds dashboard tabs, one step booking, footer portfolio link | Richer proof, less friction |
| d7d1242 | 23 Nov | Upmarket $20M to $100M, fit section, new offers, claim set | Site review: audience too small for the proof |
| d0cabc7 | 23 Nov | Hero facts on one line | Cleaner hero |
| e4de85e | 25 Nov | Two client names anonymised; heard lines, beliefs, founder story, training, case notes | No naming permission; more trust content |
| d504001 | 25 Nov | Belief scenes | Visual per message |
| c2871d0 | 25 Nov | Belief numbers, panels, closing line | Readability |
| c384941 | 30 Nov | Brand Book v0.2 applied site wide | Brand Book made the only source |
| 596340c | 30 Nov | Static fonts again | Variable fonts rendered wider |
| a6347a8 | 30 Nov | Looser headlines | Too tight to read |
| 5d23eb8 | 30 Nov | No hyphens in visible copy | Hyphens read as AI and cramped |
| adff3d9 | 30 Nov | Free tools, case pages, book page, grouped nav | Structure of a proven peer site |
| 487f2e6 | 30 Nov | NeetoCal embed, gated scorecard Sheet | Book without leaving the site |
| 38d739f | 30 Nov | Case pages in modal design; problem as four cards | Keep the approved look; simpler problem |
| f8ebca2 | 30 Nov | No fixed kit count | Count would go stale |
| 053b974 | 30 Nov | Colour, corner, spacing polish | Flat brand, three radii |
| 0b476db | 30 Nov | One yellow moment per section | Brand Book device rule |
| d9cbfd2 | 1 Dec | Calendar at top of book page; "no slides" lines out | Owner removed "no slides" |
| 548e11f | 1 Dec | Guide landing page, shorter homepage, case covers restored | Shorter homepage; owner preferred old covers |
| cbb79b9 | 1 Dec | Full width calendar; all call buttons go to book page | One booking place |
| 22073bf | 1 Dec | New NeetoCal embed URL | Old URL refused framing |
| 5a0c39e | 1 Dec | Round face photos, instant calendar, new tab fallback | Trust and fallback |
| 2e7d9ac | 1 Dec | Iframe embed; richer case page layout | Embed reliability; scannable cases |
| 94db4a7 | 1 Dec | Hero badge and two review cards | Proof above the fold |
| e345af8 | 1 Dec | $100M becomes $100M+ | Positioning wording |
| 1c1986b | 8 Dec | Big client as "a 9 figure DTC brand"; supplements case, 4 to 1 stat and real screens removed | Client agreement terms |
| 47c217d | 8 Dec | We don't work with dog supplement brands | Same agreement |
| 966c301 | 9 Dec | Inbox Sweep pages (#2) | Pages the Chrome extension links to |
| 10ba1b7 | 9 Dec | Inbox Sweep in pure code and site classes (#3) | Match the site, no screenshots |

## Appendix. All commits
- 38a8cb5 2026-03-13 Add files via upload
- d3356d9 2026-03-13 Rename klarityops.html to index.html
- 9a3a504 2026-03-13 index.html
- aacd079 2026-03-13 index.html
- 4089a06 2026-03-14 index.html
- 2c1e515 2026-03-14 index.html
- 22861f9 2026-03-20 index.html
- c50e1a7 2026-03-20 index.html
- a557720 2026-03-27 Add files via upload
- fd2cb01 2026-03-27 deleted
- bd7e29b 2026-03-27 Rename index.html.html to index.html
- 041ca21 2026-03-27 index.html
- 0f0e7cb 2026-03-27 index.html
- aed1bfd 2026-03-27 index.html
- 0aff50f 2026-03-27 index.html
- b80d2b9 2026-03-27 Update index.html
- 194e4aa 2026-03-27 index.html
- 6e906d4 2026-03-27 index.html
- c25e212 2026-03-30 index.html
- 9dbd287 2026-03-30 Add files via upload
- 51e5234 2026-03-30 Delete CC_Oatmeal_V1.webp
- dc8e609 2026-03-30 Delete ODF.png
- 30ba9f4 2026-03-30 Delete crelogotransparent.png
- dd433c3 2026-03-30 Delete Solawave-logo_1.svg
- 1978526 2026-03-30 Delete eleven austrailia logo.png
- 93176a4 2026-03-30 Delete fictiv-teal.svg
- c55383c 2026-03-30 Delete eleven_australia.svg
- 4be35cf 2026-03-30 Delete goodrx.png
- b893ed5 2026-03-30 Delete goodrx_black.svg
- cec9001 2026-03-30 Delete solawave_black.svg
- f4a2a12 2026-03-30 Delete [client logo].svg
- f1c9c57 2026-03-30 Delete pridola_design_black.svg
- d3860d0 2026-03-30 Delete [client logo]_black.svg
- 2862ece 2026-03-30 Delete pridola_design.svg
- b319a7e 2026-03-30 Delete naturalheroeslogo.svg
- 976ba59 2026-03-30 Delete naturalheroes_black.svg
- c099da6 2026-03-30 Delete herbal_goodness_black.svg
- 2fda909 2026-03-30 Delete eleven_australia_black.svg
- 6d66bd0 2026-03-30 Delete fictiv_black.svg
- 4e7f0b6 2026-03-30 Delete goodrx.jpg
- fc3d205 2026-03-30 Delete goodrx.svg
- 63244ed 2026-03-30 Delete herbal-Goodness-logo-horizontal-400_d3290da5-f067-458a-bcc4-1338fddd9ba4.avif
- 423d6bb 2026-03-30 Delete herbal_goodness.svg
- edd568d 2026-03-31 index.html
- d9ebd31 2026-03-31 index.html
- 4161898 2026-03-31 index.html
- 4df8a07 2026-04-01 index.html
- ef3cd39 2026-04-01 index.html
- 1444ed5 2026-04-01 index.html
- 1bda54f 2026-04-01 index.html
- 87e1059 2026-04-02 index.html
- f3e4722 2026-04-06 Update index.html
- 53a33d3 2026-05-10 Update index.html
- fadf289 2026-05-10 Update index.html
- 42b2e8b 2026-05-10 Update index.html
- 12a4731 2026-06-10 Update index.html
- 7d4bf3e 2026-06-11 Add files via upload
- 65b0dc9 2026-06-11 Delete index.html
- 840267d 2026-06-11 Rename index (19) copy.html to index.html
- cbf5618 2026-06-11 Delete index.html
- 1555bbb 2026-06-11 Add files via upload
- 94ded3f 2026-06-11 Rename index (19) copy.html to index.html
- b522bc2 2026-06-12 Update index.html
- 27705e0 2026-06-12 Update index.html
- fbacb79 2026-06-12 Update index.html
- 7ff5bd9 2026-06-17 Update index.html
- 7b08cbe 2026-06-19 Update index.html
- c128226 2026-06-19 Update index.html
- e0685f8 2026-06-19 Update index.html
- d256f9e 2026-06-19 Update index.html
- c645d69 2026-06-20 Update index.html
- cabc46a 2026-06-20 Update index.html
- dc88099 2026-07-08 Update index.html
- f5d8a37 2026-07-08 Update fmt.Println message from 'Hello' to 'Goodbye'
- 845cafa 2026-07-08 Update index.html
- 0c9454f 2026-07-08 update
- ee53d72 2026-07-16 Update index.html
- 1050c79 2026-08-12 Add files via upload
- ac63c29 2026-08-17 Update index.html
- ce9c2a4 2026-08-17 Add files via upload
- 87298f0 2026-10-30 Launch rebranded KlarityOps site with new hero film
- 4fb1bf9 2026-10-30 Replace demo film with walkthrough of real client builds
- 61594d4 2026-11-04 Rebuild homepage around 7 blocks and move detail to own pages
- 8f42a53 2026-11-08 Add Meta Pixel ID and give Lead event time to send before redirect
- 04a179d 2026-11-21 Reposition site around founder-in-the-middle for $5M-$25M DTC brands
- 56f8adf 2026-11-21 Simplify problem section, redesign team page, add free 5-min Loom offer
- 368b376 2026-11-21 Problem section: nine short lines in three groups; email gate on free template kits
- 0d6ec0c 2026-11-21 Home-screen problem section, hero alignment, check-mark labels instead of dots and pills, fewer guarantee mentions
- cccc619 2026-11-21 Problem section: three real pain points instead of nine symptoms
- 08038f7 2026-11-21 Add an animated diagram to each pain point
- dff9291 2026-11-21 Mobile pass: hero order and spacing, compact pain points, kits and how-it-works, plain chips
- fb2e02a 2026-11-21 Builds: live dashboard tabs and richer screens; one-step booking form; footer founder portfolio
- d7d1242 2026-11-23 Move upmarket to $20M-$100M DTC brands: new hero, fit section, Launch OS pricing, guarantees, proof row, revenue bands, claim set
- d0cabc7 2026-11-23 Hero facts on one line
- e4de85e 2026-11-25 Anonymise two client names; add heard-lines, beliefs, founder story, training block, case notes
- d504001 2026-11-25 Beliefs section: animated scene for each belief
- c2871d0 2026-11-25 Beliefs: numbers, supporting lines, scene panels, reading focus, closing line
- c384941 2026-11-30 Apply Brand Book v0.2 and the 29 Nov plan across the site
- 596340c 2026-11-30 Use the static Cabinet Grotesk and Satoshi fonts again
- a6347a8 2026-11-30 Loosen headline letter-spacing and line-height for readability
- 5d23eb8 2026-11-30 Remove hyphens from visible copy, same words
- adff3d9 2026-11-30 Add free tools, case study pages and booking page; group the nav
- 487f2e6 2026-11-30 Embed the booking calendar and add the gated scorecard Sheet
- 38d739f 2026-11-30 Case study pages in the original modal design; problem section as four cards
- f8ebca2 2026-11-30 Template form: drop the fixed kit count from title, button and thanks
- 053b974 2026-11-30 Polish colours, corners, spacing and alignment
- 0b476db 2026-11-30 Add one brand yellow moment to every section that had none
- d9cbfd2 2026-12-01 Booking page: calendar at the top; remove the "no slides" lines
- 548e11f 2026-12-01 Guide landing page, simpler homepage, restored case covers
- cbb79b9 2026-12-01 Book page: full width NeetoCal calendar; every call button opens the book page
- 22073bf 2026-12-01 Book page: use NeetoCal's new discovery-call embed URL
- 5a0c39e 2026-12-01 Book page: round face photos, calendar loads straight away, open in new tab fallback
- 2e7d9ac 2026-12-01 Book page: NeetoCal iframe embed code; case study pages: cover beside headline, fact tiles, problem and result cards, step cards, built tiles
- 94db4a7 2026-12-01 Homepage hero: floating $100M+ badge and two review cards; client names on testimonials
- e345af8 2026-12-01 Copy: $100M becomes $100M+ across the site (form revenue ranges unchanged)
- 1c1986b 2026-12-08 Client agreement fixes: 9 figure wording, remove supplements case, demo only builds
- 47c217d 2026-12-08 State that we don't work with dog supplement brands (FAQ, home FAQ, fit section)
- 966c301 2026-12-09 Add Inbox Sweep pages: privacy, report sign-up, uninstall, product (#2)
- 10ba1b7 2026-12-09 Inbox Sweep: product page in pure code, site design, tidier CSS and JS (#3)
