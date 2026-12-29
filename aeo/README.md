# AEO / SEO presence tracking

Free, automated tracking of whether this site surfaces in the search indexes
that AI answer engines retrieve from, plus one direct check of ChatGPT's
citations:

- **`gsc_pull.py`** — Google Search Console. Real Google data, including AI
  surfaces (AI Overviews) via the `searchAppearance` dimension where Google
  exposes them for the property.
- **`bing_pull.py`** — Bing Webmaster Tools. Bing's index powers ChatGPT Search
  and Copilot retrieval, so it's a proxy for whether those engines can find us.
- **`treg_pull.py`** — asks ChatGPT each target query through
  [Treg](https://treg.to)'s daily free route (`treg.ai-search.chatgpt.scrape:free`,
  30 free calls a day, never charged). Each query runs 3 times (24 calls), and
  each run keeps the answer text, the sources, and whether it searched the web
  (`retrieved`), cited `luarss.dev`, cited an owned page elsewhere
  (`owned_url_prefixes` in `targets.json`), or named the site.
- **`brief.py`** — offline. Gives each query a state (memory, retrieved_absent,
  owned_cited, named, cited), tracks how many weeks it has held, flags gaps held
  for 3 weeks and confirmed moves up, checks the control query `shui song luar`,
  and writes `briefs/<date>.md`. It suggests action types only; it never writes
  site prose.
- **`report.py`** — rolls up `results/` into a presence trend (no deps, offline).

Each run writes one snapshot to `results/<source>-<date>.json`. Committed
snapshots make git history the trend line. Other engines (Perplexity, Gemini)
stay a **manual** weekly check — the free apps, eyeballed.

## Fixed targets

`targets.json` holds brand terms + topic queries to watch. `owned_url_prefixes` lists off-site pages that count as ours (GitHub, arXiv, dev.to). **Don't reword
existing entries** once data accumulates — stable wording keeps runs comparable.
Add new ones freely.

## Setup (one-time, all free)

Only Bing is wired into the weekly workflow. Google Search Console is optional
and deferred; to enable it, `pip install google-api-python-client==2.149.0
google-auth==2.35.0`, add the `gsc_pull.py` step back to `aeo.yml`, and follow the
steps below.

### Google Search Console (deferred)
1. Google Cloud console → create a service account + JSON key.
2. Enable the **Google Search Console API** for that project.
3. Search Console → Settings → Users and permissions → add the service-account
   email (e.g. `...@...iam.gserviceaccount.com`) as a user.
4. GitHub repo → Settings → Secrets and variables → Actions:
   - Secret `GSC_CREDENTIALS_JSON` = the full JSON key contents.
   - Variable `GSC_PROPERTY` = `sc-domain:luarss.dev` (or your property URI).

### Bing Webmaster Tools
1. Verify the site at <https://www.bing.com/webmasters> (free; import from GSC
   is the fastest path).
2. Settings → API access → generate an API key.
3. GitHub repo secrets/variables:
   - Secret `BING_API_KEY` = the key.
   - Variable `BING_SITE_URL` = `https://luarss.dev/`.

### Treg (ChatGPT citations)
1. Sign up at <https://treg.to> and create a team API key.
2. GitHub repo secret `TREG_API_KEY` = the key.

The step is `continue-on-error`, so a Treg outage never blocks the Bing snapshot.

## Run

Automated: `.github/workflows/aeo.yml` runs weekly (Mondays) and on manual
dispatch, committing new snapshots.

Local:

```bash
pip install -r aeo/requirements.txt

# Bing
export BING_API_KEY='...'
python aeo/bing_pull.py

python aeo/report.py
```

## Notes

- GSC data lags ~2–3 days; the puller ends its 28-day window before the freshest
  incomplete days.
- Action SHAs in the workflow are pinned; bump them deliberately.
- `deploy.yml` ignores `aeo/**`, so snapshots don't trigger site rebuilds.
