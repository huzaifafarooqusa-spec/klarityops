# Pages and sections: what they say and why

State at commit 10ba1b7 (9 Dec 2026). "Why" points to the decision log.

## Homepage (`index.html`), in order

1. **Hero `#home`**
   - Eyebrow: "For founder led ecommerce brands, $10M to $100M+".
   - H1: "What got you to $10M won't get you to $100M+." Lead: "You're stuck running the business instead of growing it. We take day to day operations off your plate with a system your team and AI run for you. Live in 30 days."
   - Buttons: "Book a free 20 min call" (to `book.html`) and "Get your free Loom". Dry line: "20 minutes, with the people who build it."
   - Facts on one line: 9 figure DTC brand ops, 35+ brands from $2M to 9 figures, 4x Asana certified and ClickUp certified.
   - Visual: hero film plus a floating "9 figure DTC brand" badge and two verified review cards.
   - Why: tagline from the Brand Book (30 Nov). Problem first, no founder story (7 Dec). Facts on one line (23 Nov). Badge and review cards (1 Dec). "No slides" line replaced (1 Dec).
2. **Logo strip**: client logos, scrolling, desktop only. Label on two lines.
3. **Problem `#friction`**: "You're not slow. Everything just runs through you." Four short cards: every decision waits for you, work waits between teams, more people more questions, nothing moves when you step away. Closing line: "We fix the cause, in 30 days."
   - Why: pain points, not symptoms (21 Nov). After eight versions in two weeks the owner settled on four short cards (30 Nov). See the problem section history in the decision log before you redesign it.
4. **How it works `#system`**: "Done for you, live in 30 days." Three step stepper (Klarity week 1, Kontrol weeks 2 to 3, Kompounding week 4 on), each with a demo data UI (workstream map, board, scorecard) and "You keep" lines. "About 3 hours from you."
5. **Proof `#case-studies`** (tint): "Operators who've been where you are." Pridola and Solawave cards with count up numbers and case links. Labels say "Client reported" or "Delivered system".
6. **Founder `#founder`**: Hasan Ijaz, Founder and Strategy Lead. "I ran ops inside a 9 figure DTC brand." Short story, link to his background. Sits below proof on purpose: story never leads.
7. **Pricing `#engagement`**: "A small step in. Fixed prices." Four rungs: Free Loom $0, Deep check $1,000, The 30 Day Founder Freedom Build $10,000 (featured, Seal "Live by day 30"), Retainer $2,500/mo. Guarantee block with two guarantees. "Prices as of Nov 2026. Never billed by the hour."
8. **Free `#free`** (tint): "Free templates, with the guide to set them up. Not at $10M yet? Start here." Featured Founder Bottleneck Scorecard, link to all 12 kits and the free tools. Under $10M visitors are routed here.
9. **FAQ `#faq`**: "Questions we hear on every call." Includes the dog supplement exclusion.
10. **Closing CTA `#book-cta`**: navy box, lowercase "stop running it. start growing it." with the Stop. Then the kit band and footer.

Moved off the homepage on 1 Dec to keep it short: the fit box (to FAQ) and the beliefs section (to Team).

## Shared parts on every page

- Nav: grouped menus Free tools, Builds, Case studies, About, plus the call button.
- Closing navy statement (lowercase line with the Stop), the kit band "Get the kit, plus every other free template." and "Book your free call".
- Footer with the founder portfolio link.
- Phone: sticky bottom call bar.

## Other pages

| Page | H1 | Notes |
|---|---|---|
| `asana.html` | Every owner and number in one place. | Builds page. Five artefact tabs ("Five pieces. Each one answers a question you answer today."), training block, Pridola proof. Demo workspace screens only. |
| `clickup.html` | Stop being the answer to every question. | Same structure as Asana. Demo screens in `assets/clickup`. |
| `case-studies.html` | Here is what we found, and what we built. | Case cards, "Results you can verify", verified reviews. |
| `case-pridola.html`, `case-solawave.html`, `case-black-and-black.html` | Case headline | Fixed order: company, problem, what we did, what changed, evidence. Cover beside headline, fact tiles, problem and result cards, step cards, built tiles. Black and Black is "What I did" (founder's own brand). |
| `team.html` | Operators who've been there, building yours. | Three people tied to a stage: Hasan Klarity, Amna Kontrol, Huzaifa Kompounding. Training block, beliefs ("What we believe.") with animated scenes. Team video removed 21 Nov. |
| `faq.html` | Questions founders ask before they book. | Full list, fit section ("Fit matters more than a sale"), dog supplement note. |
| `roadmap.html` | What we build next, as your brand grows. | Revenue stage roadmap. |
| `book.html` | Talk to an operator. | Full width NeetoCal iframe at the top, call steps, stats, quote, round face photos, new tab fallback. Free Loom alternative. No sticky bar. |
| `tools.html` | Free tools for founders still running the day to day. | Hub for five browser only tools and the 12 kits. |
| `founder-dependency-check.html`, `ai-readiness-check.html` | Question H1 | Yes or no checks, logic in `assets/js/tools.js`. |
| `weekly-scorecard.html` | The week on one page. Green, amber or red. | Gated link to the Sheets template. |
| `priorities-bridge.html`, `meeting-cost-calculator.html` | Tool H1 | Browser only, no data saved. |
| `founder-bottleneck-scorecard.html` | Are you the bottleneck? | Guide landing page: tablet slideshow, three field form, then `scorecard-ready.html`. |
| `inbox-sweep.html` and `inbox-sweep/` | Your Asana Inbox, minus the automation noise. | Chrome extension product page in pure HTML and CSS mockups, privacy policy, report sign up, uninstall reasons. Uses site classes; extra CSS only in `inbox-sweep.css`. |
| `brand.html` | The KlarityOps brand | Internal brand guide page. |
| `404.html` | this page has no owner. | Navy statement style. |

## Removed pages and content

- Supplements brand case page: removed 8 Dec, redirects to `/case-studies` in `vercel.json`.
- Real client workspace screenshots: replaced with demo stills 8 Dec.
- Team video, hero founder video, nine card problem grid, phone home screen problem, beliefs on the homepage, fit box on the homepage: all removed; see the decision log.
