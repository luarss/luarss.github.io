# Audit: can Google and AI search read luarss.dev?

Checked 2026-12-29 against the live site (https://luarss.dev/), the repo on `topic/hugo-dev`, and Google Search Console URL Inspection for `sc-domain:luarss.dev` (via Treg, free on the connected account).

Overall: every search and AI search crawler checked is allowed. All ten top pages are indexed and served as static HTML. One real problem: two posts declare a canonical that points to a dead page on another domain.

## Who can read the site

Source: https://luarss.dev/robots.txt (HTTP 200, served by GitHub Pages; matches `hugo/layouts/robots.txt`).

| Crawler | Verdict | Governing lines |
|---|---|---|
| Googlebot | Allowed | No own group, so `User-agent: *` / `Allow: /` / `Disallow: /tags/` / `Disallow: /categories/` |
| Bingbot | Allowed | No own group, so the same `User-agent: *` group |
| OAI-SearchBot | Allowed | `User-agent: OAI-SearchBot` / `Allow: /` / `Disallow: /tags/` / `Disallow: /categories/` |
| Claude-SearchBot | Allowed | `User-agent: Claude-SearchBot` / `Allow: /` / `Disallow: /tags/` / `Disallow: /categories/` |
| PerplexityBot | Allowed | `User-agent: PerplexityBot` / `Allow: /` / `Disallow: /tags/` / `Disallow: /categories/` |

Training crawlers (GPTBot, anthropic-ai, Google-Extended, CCBot, Bytespider, Applebot-Extended, Amazonbot) get `Disallow: /`. That matches the intended Content Signals policy `search=yes, ai-train=no, ai-input=yes`. Blocking Google-Extended does not affect Google Search or AI Overviews.

The two disallowed paths cover nothing real. `hugo.toml` sets `disableKinds = ["taxonomy", "term"]`, so `/tags/` and `/categories/` are not built, and the sitemap does not list them.

Sitemap: https://luarss.dev/sitemap.xml lists 10 URLs: `/`, `/now/`, `/posts/`, `/about/`, `/projects/` and five posts. Every top page except `/llms.txt` is in it. `/about/` and `/projects/` have no `<lastmod>`.

Host variants all 301 to `https://luarss.dev/`: `http://luarss.dev/`, `https://www.luarss.dev/` and `https://luarss.github.io/`. `/about` redirects to `/about/`.

## Pages

Index status comes from Search Console URL Inspection. Every page returned `verdict: PASS`, `robotsTxtState: ALLOWED`, `indexingState: INDEXING_ALLOWED` and `pageFetchState: SUCCESSFUL`, crawled as mobile. Every page is served with HTTP 200, has no `X-Robots-Tag` header, and has `<meta name=robots content="index, follow">`. No top page uses `nosnippet`, `data-nosnippet` or `max-snippet`. The site is static Hugo, so the body text is in the raw HTML and nothing important needs JavaScript. The only exception is `/search/`, which runs client-side.

| Page | Index (last crawl) | Title | H1 | Declared canonical | Clicks from home |
|---|---|---|---|---|---|
| / | Submitted and indexed (2026-12-23) | Shui Song Luar | Shui Song Luar | self | 0 |
| /about/ | Submitted and indexed (2026-12-22) | About \| Shui Song Luar | About | self | 1 |
| /posts/cybersg-atlas-chatbot/ | Submitted and indexed (2026-11-14) | Building the CyberSG Atlas Chatbot in Four Weeks \| Shui Song Luar | same as title | self | 1 |
| /projects/ | Submitted and indexed (2026-12-08) | Projects & Publications \| Shui Song Luar | Projects & Publications | self | 1 |
| /posts/building-robust-ai-research-agents/ | Submitted and indexed (2026-12-21) | Building Robust AI Research Agents: A tale of five specialists \| Shui Song Luar | same as title | **https://soranovaai.github.io/post/deep-research (404)** | 2 |
| /llms.txt | Submitted and indexed (2026-12-09) | n/a (text/plain) | n/a | none | 1 (footer) |
| /now/ | Submitted and indexed (2026-12-22) | Now \| Shui Song Luar | Now | self | 1 |
| /posts/openroad-mcp-let-ai-close-your-timing/ | Submitted and indexed (2026-10-23) | OpenROAD MCP: Let AI Close Your Timing \| Shui Song Luar | same as title | self | 1 |
| /posts/ | Submitted and indexed (2026-12-09) | Posts \| Shui Song Luar | Posts | self | 1 |
| /posts/multi-agent-systems-23x-cheaper/ | Submitted and indexed (2026-10-23) | Multi-Agent Systems Are 23x Cheaper Than Deep Research Models with Higher Quality \| Shui Song Luar | same as title | **https://soranovaai.github.io/post/multi-agent-hypothesis-generation-benchmark (404)** | 2 |

I crawled internal links from the home page four levels deep and found 13 internal URLs, all HTTP 200, with no broken links. Every top page is at most two clicks from the home page.

Authorship. `/about/` says who runs the site in plain text: "I'm an AI & Systems Engineer at NUSX Labs, part of NUSX…". Each of the four posts shows a visible byline in `post-meta` ("November 12, 2026 · 5 min · Shui Song Luar") and has `<meta name=author content="Shui Song Luar">`. Its `BlogPosting` JSON-LD has `"author": {"@id": "https://luarss.dev/#person"}`, which resolves to the `Person` node on the same page with `sameAs` set.

## Fixes, ranked

1. **Remove the dead cross-domain canonicals on the two SoraNova posts.** `hugo/content/posts/building-robust-ai-research-agents.md:10` has `canonicalURL: "https://soranovaai.github.io/post/deep-research"`, and `hugo/content/posts/multi-agent-systems-23x-cheaper.md:9` has `canonicalURL: "https://soranovaai.github.io/post/multi-agent-hypothesis-generation-benchmark"`. Both targets return HTTP 404. Search Console shows Google overriding them for now: `userCanonical` is soranovaai.github.io and `googleCanonical` is luarss.dev. But this tells Google and every AI crawler that the luarss.dev copy is a duplicate of a page that does not exist. If the originals are gone for good, drop `canonicalURL` so the pages point to themselves. If they moved, point it at the new live URL instead.
2. **Tell Google the two posts have changed once fix 1 ships.** Search Console last crawled `/posts/multi-agent-systems-23x-cheaper/` on 2026-10-23, and that page received 7 impressions with no clicks in the baseline window. After the canonical fix, use "Request indexing" in URL Inspection for both posts, and update their `lastmod` so the sitemap reflects the change.
3. **Give `/posts/` a real description.** Served: `<meta name=description content="Posts - Shui Song Luar">`. That is PaperMod's fallback text. The page had 7 impressions at position 7.9. Add a one-line `description` for the section, for example in `content/posts/_index.md`, saying what the posts cover. CLAUDE.md asks for `description` in front matter.
4. **Mark up About and Now as what they are.** `/about/` emits `ProfilePage` and a `BlogPosting` headlined "About" with a "5 min" reading time. `/now/` emits `BlogPosting` "Now". Both come from PaperMod's schema template, and the second type contradicts the first. Override it under `hugo/layouts/` so these pages are not labelled as blog posts. Do not edit the theme.
5. **Add `lastmod` to `/about/` and `/projects/` in the sitemap.** Served: `<url><loc>https://luarss.dev/about/</loc></url>` and `<url><loc>https://luarss.dev/projects/</loc></url>`, both without a date. `/about/` is the page with the most impressions (116). Set `lastmod` in their front matter, or enable `enableGitInfo`, so crawlers see when they change.
6. **Decide whether `/search/` should be indexed.** It is `index, follow`, it got 2 impressions in the baseline, and its content only exists after JavaScript runs (Fuse.js). A results page with no static content does nothing for search. Add `robots: noindex` in its front matter, or leave it if you are happy with it.

## Manual checks

- Search Console → Settings: check the setting that covers Search generative AI / AI features and confirm the property shows as included. The API does not expose it, so the agent could not read it.
- The site is served directly from GitHub Pages (`server: GitHub.com`), not through Cloudflare, so there are no Cloudflare AI bot settings to check. If Cloudflare is ever put in front of the site, check that "Block AI bots" and AI Crawl Control do not override robots.txt for OAI-SearchBot, Claude-SearchBot or PerplexityBot.
- Bing Webmaster Tools was not checked. Treg has no free Bing endpoint for it, so verify Bing indexing by hand if it matters.
