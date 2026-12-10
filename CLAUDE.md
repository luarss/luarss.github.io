# Repo Guide

Personal site for Shui Song Luar. Hugo + PaperMod theme. Deployed to GitHub Pages from `topic/hugo-dev` via `.github/workflows/deploy.yml`

## Layout

- `hugo/content/` — Markdown content. `about.md`, `now.md`, `posts/`, `projects/`.
- `hugo/layouts/` — Site-specific layout overrides. Anything here overrides the theme. `robots.txt` is a *layout* (templated, production-gated), not a static file.
- `hugo/static/` — Verbatim static files (e.g. `llms.txt`).
- `hugo/themes/PaperMod/` — Theme, pulled in as a git submodule. **Do not edit theme files**; override by adding files under `hugo/layouts/`.
- `hugo/hugo.toml` — Site config. Schema, params, menu, social icons all live here.

## Commands

- Local dev: `cd hugo && hugo server -D`
- Production build (verify before commit): `cd hugo && hugo --environment production --minify`
- Inspect rendered HTML: read `hugo/public/<path>/index.html` after a build.
- Tests (run on every PR by `.github/workflows/ci.yml`): `python3 -m unittest discover -s tests -v`. Includes the About/Now pairing test, which fails when a change touches only one of `about.md` and `now.md`; the `skip-about-now` PR label (or `PR_LABELS=skip-about-now` locally) skips it for typo-level fixes.
- Site checks (also run on every PR by `.github/workflows/site-checks.yml`): `python3 scripts/check_site.py hugo/public hugo/hugo.toml` after a production build. Fails when any JSON-LD `sameAs` drifts from `hugo.toml` or the robots.txt Content Signals change.

## Conventions

- Read `VOICE.md` at the repo root before writing or editing any prose under `hugo/content/`. Blog posts are meme-forward, LinkedIn is light touch, About and Now stay straight.
- No single-shot blog posts without prompts. Never write a post in one pass. Start from the author's own draft or outline, iterate, and save every prompt used, in order, in `prompts/<post-slug>.md`. This rule lives here only; nothing in CI enforces it.
- Content front-matter should include `description` (used for meta description, OG, and JSON-LD) and `keywords`. Don't leave placeholder `summary: "about"`-style fields.
- Two JSON-LD sources on each page: PaperMod's built-in (`themes/PaperMod/layouts/partials/templates/schema_json.html`) and our extension (`layouts/partials/extend_head.html`). Production-only — `hugo.IsProduction` gates them. When debugging schema, build with `--environment production`.
- Person/site identity lives in `[params.schema]` in `hugo.toml` (`publisherType`, `sameAs`). Keep `sameAs` in `hugo.toml` and the per-page Person JSON-LD in `extend_head.html` in sync.
- `robots.txt` declares Content Signals (`search=yes, ai-train=no, ai-input=yes`). Preserve that policy when editing.

## Don't

- Don't add AI-only content variants — Google's AI optimization guidance is to write for humans and keep standard SEO clean.
- Don't bypass the theme by writing into `themes/PaperMod/`; create an override under `hugo/layouts/`.
