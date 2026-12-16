# KlarityOps website (instructions for coding agents)

Static HTML site for klarityops.com. `main` auto deploys to production on Vercel,
and this repo is public.

Full rules, design system, section decisions and the history of every commit:
`.claude/skills/klarityops-site/` (start with `SKILL.md`). Read it before any
change to copy, design, forms or pages.

## Hard rules

- Edit files in this repo directly. Do not regenerate pages from the old local
  `site-src/build.py`; it is stale since 8 Dec 2026 and would undo removals.
- Work on a branch and open a PR. Merging to `main` publishes the site.
- Visible copy only: never change form values, offer names in JS, table names,
  webhook or NeetoCal URLs, or tracking event names.
- No dashes or hyphens, "!" or emoji in visible copy. Sentence case.
- Only the clients listed in the skill may be named. The big client is always
  "a 9 figure DTC brand", with no name, logo, revenue figure or screenshots.
- Brand: white page, Klarity Blue #2F5BFF actions, navy #0A1A3F anchor blocks,
  yellow #FFE14D as a marker only, one yellow moment per section. Cabinet
  Grotesk and Satoshi static fonts. Flat: no glows or decorative gradients.
- Sell outcomes, lead with the visitor's problem, short headline plus a real
  visual in every section.
- Commit messages say what changed and why.
