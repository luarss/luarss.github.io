# Change log

One line per change to the live site, for the weekly before-and-after check (playbook step 11). Compare Search Console clicks and position for the page in the 28 days before and after.

| Date | Page | Change | Why |
|---|---|---|---|
| 2026-12-29 | /posts/building-robust-ai-research-agents/ | Removed `canonicalURL` to soranovaai.github.io/post/deep-research | Canonical target returns HTTP 404 to crawlers (SPA on GitHub Pages). audit.md fix 1 |
| 2026-12-29 | /posts/multi-agent-systems-23x-cheaper/ | Removed `canonicalURL` to soranovaai.github.io/post/multi-agent-hypothesis-generation-benchmark | Same as above. audit.md fix 1 |
| 2026-12-29 | All pages (sitemap) | Enabled Hugo git info (`enableGitInfo`, `[frontmatter] lastmod = [":git", "lastmod", "date", "publishDate"]`) and `fetch-depth: 0` on the deploy checkout | /about/ and /projects/ had no `<lastmod>` in the sitemap; every page now gets its last commit date. audit.md fix 5 |
| 2026-12-29 | /search/ | Added `robotsNoIndex: true` to search.md (already had `sitemap.disable`) | Content only renders after JavaScript; keep it for visitors but out of the index. audit.md fix 6 |
| 2026-12-29 | /about/ | ProfilePage JSON-LD `dateModified` now uses the page's git date instead of build time (`extend_head.html`) | It claimed the page changed on every deploy and disagreed with the theme's `dateModified`. Follows audit.md fix 5 |
