# What makes AI engineering content spread: notes

Research for issue 27, run 2026-12-11. Raw data per platform: [tiktok](tiktok.md), [reddit](reddit.md), [youtube](youtube.md), [x](x.md), [hackernews](hackernews.md). This is a snapshot. Counts were taken on the run date.

Not covered: LinkedIn post search and search volume. Both need paid Monid endpoints (Apify about $0.31, DataForSEO $0.09) and were skipped on purpose. The free `sft /free/linkedin/search` only finds profiles, not posts.

## Hook patterns that recur across platforms

1. **Confession or reversal in the first person.** Reddit "I can barely code anymore" (4,599 upvotes, 10x the next Claude Code post). YouTube "Why I Cancelled My Claude Code Subscription" (690K). HN "I quit big tech to build with AI" (890). The opener admits something before it teaches anything.
2. **A concrete number or object in the first line.** "$200 a month", "$300,000", a £2.39 OBD dongle, "1,122 public GitHub files", "4x quota per token". On HN, 22.8% of 100+ titles contain a number vs 16.3% of the ones that stalled.
3. **Exposé or audit: "tool X does Y behind your back."** This takes most of the top of HN (sends your email, backdoor, exposes passwords, transcript sent to model, silent training) and the vibe-coded app security lists on TikTok (386K and 401K). People share what protects them.
4. **An outsized result, shown rather than explained.** TikTok: GTA 6 on PC, a Roblox game in 5 minutes, Claude fixing your router. YouTube: "hack my dad's car" (689K). Tutorials in the same searches sit at 11K–23K.
5. **Naming the reader's fear, then promising simplicity.** "Too technical or too basic" (5.9M), "you're getting left behind" (4.8M), "Stop building basic chatbots" (227K).
6. **Saveable reference material.** On X, creators without launch news get reposts for one-page diagrams, article links and eval method sheets. On TikTok, "screenshot this list" checklists work the same way.

## What stalls

- `Name – what it does` launch titles. 56.6% of HN AI stories under 10 points use the tagline shape, vs 30.2% of 100+ stories. Show HN makes up 31.5% of the stalled ones.
- "I built an MCP server" with no personal hook (Reddit 3–26 upvotes, vs 400+ for "I'm 58 and vibecoded an app").
- "Everyone is talking about X" openers (X: 9–11 reposts).
- Hype words show up equally among winners and losers (0.7% vs 0.8%), so they buy nothing.

## Recurring topics and open questions

| Topic | Where it showed up | Open gap |
|---|---|---|
| Usage limits and cost | TikTok (4 videos 270K+), Reddit "what cut my usage", HN "4x quota" | Lots of hacks, little measurement |
| "Did the model get worse?" | Reddit (162 upvotes in under a day), X evals niche | Nobody brings data. A reproducible regression check is unanswered. |
| Securing vibe-coded apps | TikTok lists (386K, 401K), Reddit question thread | The only concrete authorization test (two accounts, swap IDs, check RLS) sits at 1 upvote |
| What a coding agent sends and touches | HN top 30 (5 stories) | Fits the existing supply-chain post's angle |
| AI engineer vs engineer who uses AI | YouTube comments, TikTok career videos | Hype-heavy roadmaps; commenters want an honest view of hiring |
| Vendor lock-in on subsidized plans | YouTube top comment (1,277 likes) | Not addressed by the creator |

## Post ideas checked against VOICE.md

Drafting waits on an outline from you (no-single-shot-posts rule). These are candidates only.

### 1. Did Claude actually get dumber? A regression check you can run (blog)

- **Why it should spread:** the Reddit question is unanswered and fast-growing, evals content earns reposts on X without a big name behind it, and HN rewards evidence over vibes.
- **VOICE fit:** argues the belief "Test against the live model, and read the logs after launch". The working-engineers audience, with receipts as the proof. Possible opener: "narrator: it had not" or the galaxy-brain escalation of "vibes-based benchmarking".
- **Needs from you:** a real small eval run (prompts, pass rates before and after, cost). Without numbers it breaks the receipts rule.
- **Title (straight, ≤70 chars):** "How I Check Whether a Model Update Made My Agent Worse"

### 2. The authorization test nobody upvoted: securing a vibe-coded app (blog)

- **Why it should spread:** security checklists are a repeat winner on TikTok, the Reddit thread left the one concrete method at 1 upvote, and HN favours audit stories.
- **VOICE fit:** argues "Guarantees belong in code, not in the prompt". Show RLS policies or a test that swaps user IDs instead of a prompt that says "be secure". The structure hook → what broke → what I did → receipts fits directly.
- **Needs from you:** an app you've built (or a test fixture) where you can show the failure first. Self-deprecating version: "I'm the one who shipped the IDOR first."
- **Title:** "Testing Authorization in an AI-Built App With Two Accounts"

### 3. "AI engineer" is two jobs: what I actually do all day (LinkedIn first, blog later)

- **Why it should spread:** career content pulls hundreds of thousands of views but comment sections push back on the hype. An honest working-engineer view is the gap, and the confession/time-contrast opener is the top hook pattern.
- **VOICE fit:** LinkedIn component: open with a personal arc or time contrast, one specific ask, no emoji, ≤1,500 chars, sg-tech-circle audience. Run through `/linkedin-post` once you have notes.
- **Needs from you:** your own arc (what the role was vs what it is now) and one real example from NUSX work.

Recommendation: start with #1. It's the clearest open gap across three platforms, it suits the evals vocabulary already in VOICE.md, and the eval harness it needs is small.
