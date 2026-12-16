# KlarityOps design system (as built on klarityops.com)

Source of truth: `assets/css/site.css` `:root` tokens and the Brand Book v0.2
layer at the end of the file. Brand guide page: `brand.html`.

## Colour tokens

| Token | Hex | Use |
|---|---|---|
| `--blue` Klarity Blue | `#2F5BFF` | Buttons, labels, links, active states, the Stop on white |
| `--blue-600` | `#1F45E6` | Button hover |
| `--blue-700` | `#1A38BA` | Text links |
| `--blue-50` | `#EEF3FF` | Active fill, soft chips |
| `--blue-100` | `#DCE5FF` | Active border |
| `--navy` | `#0A1A3F` | Anchor blocks only: closing CTA, results, beliefs, footer, one featured card |
| `--navy-2` | `#13275A` | Raised surface on navy |
| `--ink` | `#0E1A33` | Headings |
| `--text` | `#2E3B57` | Body |
| `--muted` | `#5E6A85` | Secondary text, the dry line |
| `--line` | `#E4E9F2` | Card borders, dividers |
| `--line-2` | `#CDD6E6` | Stronger lines, dashed connectors |
| `--bg` | `#FFFFFF` | Page |
| `--bg-2` | `#F5F7FC` | Alternate section tint (`.sec-tint`) |
| `--yellow` | `#FFE14D` | Highlighter marker, the Stop on navy, step numbers on navy |
| `--yellow-50` | `#FFF8D6` | Pale note fill |
| `--green` | `#0F9F6E` | Status green only (scorecards) |
| `--red` | `#D93B41` | Status red only (problem, "waits on you") |
| `--on-navy` | `#DCE3F5` | Body text on navy |
| `--on-navy-2` | `#93A0BD` | Muted text on navy |

How the colours are used (measured on the live site, 7 Dec 2026):
- The page is white. Tint `#F5F7FC` alternates sections. Navy is rare.
- Blue does the work. Yellow is never text on white; it is a marker behind a
  key phrase with ink text on top, or the full stop on navy.
- Cards: white, 1px `#E4E9F2` border, 18px radius, flat.
- Green, amber and red appear only as status in scorecards and diagrams.

## Type

- Display: Cabinet Grotesk 500, 700, 800. Body: Satoshi 400, 500, 700.
- Self hosted static woff2 in `assets/fonts`. The `*-Variable.woff2` files in
  that folder are unused leftovers; the variable cut renders wider than the
  approved designs (fixed 30 Nov, commit 596340c).
- Headlines: letter spacing about -0.02em in the brand layer, never tighter;
  line height 1.1 to 1.16 (loosened 30 Nov for readability, a6347a8).
- Closing statement headline is lowercase (`.lc`) and ends with the Stop.
- Sentence case everywhere. No mono uppercase labels.

## Shape, spacing, shadow

- Corner radii: 12 (buttons, small UI), 18 (cards), 24 (big panels, film),
  32 (closing CTA box). Reduced from ten sizes to three on 30 Nov (053b974).
- Buttons: blue, 12px radius, about 52 to 54px tall, weight 700, no shadow,
  no glow.
- Section padding about 104px desktop; even spacing after the logo strip and
  around navy bands.
- Shadows are navy tinted (`rgba(10,26,63,…)`) and only on floating visuals
  (hero film, review cards, mockups). Never under buttons.
- No glows, radial washes or decorative gradients. The Brand Book layer turns
  the old ones off (`.pain::before`, `.demo::before`, `.fit::before`,
  `.cta-box::before`). The only gradient left by design is the `.hl` marker.

## Brand devices

- The highlighter `.hl`: yellow marker that draws in behind one phrase per
  heading on white sections.
- The Stop: a yellow full stop ending a lowercase headline on navy; blue on
  white (`.stop`, `.stop.on-white`).
- The K Strip, the Owner Tab, the day 30 Seal ("Live by day 30") and the end
  stop. Never use the end stop together with the K Strip.
- One yellow moment per view (up to three on loud surfaces). Since 30 Nov
  (0b476db) every section has exactly one: highlighter on white, yellow word
  on navy, yellow step numbers on the book page, yellow top edge on tool boxes.
- Check mark icons instead of dots for labels and lists. Plain text instead of
  pill chips for trust rows, badges and tags (21 Nov, 0d6ec0c).
- Logo: a K made of a bar plus a yellow check mark. Name written "KlarityOps".

## Motion

- Ease `cubic-bezier(.2,.7,.2,1)`; tick ease `cubic-bezier(.3,1.5,.5,1)`.
- Durations: 180ms micro, 400ms move, 600ms draw, 1400ms fill.
- Scroll reveals, count up numbers, marker draw in, animated SVG diagrams.
- Respect reduced motion.

## Visual language

- Every section: short headline plus one real visual. Visuals are UI built in
  HTML and CSS (boards, scorecards, workstream maps, chat, calendars), demo
  workspace screenshots, or the hero films.
- Hero films (`assets/video/film-a*.mp4`, `film-b*.mp4`): muted autoplay
  loops, no logo, no music, separate 4:5 phone cuts (`-m`).
- Demo data is tagged "Demo data" or "Example".
- Team photos are real, on a navy and blue studio ground, round crops on the
  book page.

## Mobile

- Designed on its own, not stacked desktop.
- Hero order on phones: eyebrow, h1, lead, buttons, facts, film.
- Logo strip scrolls on desktop only; hidden on phones.
- Sticky bottom bar with the call button on phones (hidden on `book.html` and
  pages without a hero button row).
- Compact lists instead of card grids; how it works checklists hidden.
- Check with an iPhone width headless shot with reduced motion; the preview
  pane can catch animations half way.
