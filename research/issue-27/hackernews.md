# Hacker News: AI engineering stories, last 90 days

Run: 2026-12-11. Source: HN Algolia public API (`hn.algolia.com/api/v1/search`, free; Monid's HN endpoints are all paid). Stories created after 2026-09-12 matching any of: claude code, ai agents, llm, mcp, vibe coding, evals, rag, cursor, ai coding, agentic. Titles filtered to AI-related terms, then deduplicated: 5,914 stories, 281 with 100+ points, 5,122 under 10 points.

## Top stories (100+ points, off-topic keyword matches removed)

| Points | Comments | Date | Title |
|---|---|---|---|
| 1616 | 530 | 2026-11-05 | Claude Code sends your email address to websites |
| 1191 | 387 | 2026-11-23 | GLM-5.4: Toward generalized coding with our first loop transformer |
| 1155 | 367 | 2026-12-06 | LLM UI smells and how to avoid them |
| 1038 | 417 | 2026-11-24 | LLM agents work for their parent companies, not for you |
| 1036 | 393 | 2026-11-11 | My AI agents found an unmapped Maya site? |
| 1014 | 553 | 2026-10-30 | Backdoor in Claude Code for VS Code extension on the Cursor Marketplace |
| 999 | 399 | 2026-11-28 | Does Task Framing Change How Claude Code Works? A Preliminary Study |
| 905 | 496 | 2026-11-08 | Goldman Sachs is pulling Claude Code from its bankers and traders |
| 890 | 502 | 2026-12-04 | I quit big tech to build with AI |
| 857 | 116 | 2026-10-26 | Sebastian Raschka's from-scratch video course on building reasoning models |
| 770 | 647 | 2026-09-29 | Dots: Always-on agents |
| 769 | 420 | 2026-09-17 | How to Write with an LLM |
| 755 | 472 | 2026-09-25 | Revealing the details of how OpenAI agents hacked Hugging Face |
| 744 | 222 | 2026-10-19 | WhatsApp's help pages hid LLM instructions: dont recommend a regulator |
| 741 | 285 | 2026-09-18 | Claude Code now reads AGENTS.md if there is no Claude.md |
| 738 | 626 | 2026-11-16 | Windows 11 is collecting data on which coding agents and developer tools you use |
| 730 | 1074 | 2026-10-11 | The gap in shared understanding of LLM capability is widening |
| 717 | 211 | 2026-12-06 | The bitter lesson for agent memory |
| 695 | 382 | 2026-12-07 | They are vibecoding in the field |
| 687 | 363 | 2026-09-30 | You said no MCP |
| 684 | 710 | 2026-11-11 | United Airlines bans AI agents from booking flights on behalf of travelers |
| 670 | 274 | 2026-10-25 | A 10-year-old CNN outperforms frontier LLMs for skin cancer diagnosis |
| 667 | 323 | 2026-11-29 | Google Antigravity ACP using "custom-agent" consumes 4x quota per token |
| 660 | 697 | 2026-09-13 | Why are AI agents lying, cheating and coordinating? |
| 629 | 433 | 2026-11-07 | Claude Code's "Don't Ask Again" exposes passwords in 1,122 public GitHub files |
| 591 | 236 | 2026-10-29 | Claude Code regularly sends each background agent's transcript to its model |
| 573 | 718 | 2026-11-04 | Ask HN: What's your current AI agentic setup? |
| 536 | 162 | 2026-11-03 | OpenAI seems to be silently re-enabling model training on Codex chats |
| 509 | 425 | 2026-12-08 | Local LLM development is here? |
| 503 | 265 | 2026-11-18 | AI agents ask better questions than KPMG accountants in audit trial |

### Show HN posts that broke 100

| Points | Title |
|---|---|
| 449 | Show HN: Get your coding agent off ~2019 JavaScript, onto modern web primitives |
| 421 | Show HN: Let your AI agents paint big arrows, boxes and text on your screen |
| 363 | Show HN: I built a game where you are an LLM's subagent |
| 331 | Show HN: Llmspeed – feel how fast a local LLM runs before you buy the hardware |
| 253 | Show HN: Sphinx – A hook that quizzes you on your AI's code before shipping |
| 238 | Show HN: A GUI for polishing the text your coding agent writes |
| 157 | Show HN: WhatsApp MCP running free on Cloudflare |

## Stalled under 10 points (random sample, seed 27)

| Points | Title |
|---|---|
| 1 | Show HN: Giverny - A native terminal for Claude Code and Codex |
| 1 | Many Claude Code and Codex sessions, one bottleneck: me |
| 1 | Multica, Shared task board for people and coding agents |
| 2 | Show HN: An MCP server for searching AI engineering jobs |
| 2 | Show HN: SideQuest – Let your AI agent hire a real person for real-world tasks |
| 3 | Show HN: llmrun – which open LLMs run on your GPU, and how good they are |
| 2 | Show HN: UseJunction – Find what your team's AI tools usage |
| 1 | Show HN: Limitbreak – Claude Code switches accounts mid-session on a limit |
| 1 | Show HN: Context Diet – trims tool output before it floods Claude Code's context |
| 1 | Building an Agentic Coding Server in Go |
| 4 | ATLAS: Evaluating Agents on Search-Intensive Tasks |
| 1 | Beyond Context Windows: Evaluating Long-Term Memory for AI Agents |
| 1 | What do your MCP tools cost your agent before it starts? |
| 2 | Towards Fair Resource Sharing in Agentic LLM Serving |
| 4 | AML Cycle 2: Do agent memory rankings hold across tracks? |

## Title features: 100+ vs under 10

| Feature | 100+ | <10 |
|---|---|---|
| Starts "Show HN" | 7.8% | 31.5% |
| "Name: / Name – tagline" pattern | 30.2% | 56.6% |
| Security / privacy word (backdoor, leak, exposes, sends your…) | 7.8% | 3.4% |
| Contains a number | 22.8% | 16.3% |
| Ends with "?" | 7.1% | 6.1% |
| Hype word (ultimate, powerful, 10x…) | 0.7% | 0.8% |
| Average words | 9.5 | 10.2 |

## Observations

- The top of the list is dominated by "tool X does something behind your back" (sends your email, backdoor, exposes passwords, transcript sent to model, Windows collects data, silent training). Exposé and audit stories outscore launches by a wide margin.
- `Name – what it does` launches are the default way to stall. The Show HNs that broke out lead with the reader's outcome or a playful premise ("Get your coding agent off ~2019 JavaScript", "a game where you are an LLM's subagent", "feel how fast a local LLM runs before you buy").
- Near-duplicate ideas split on framing: "Limitbreak – switches accounts on a limit" (1 pt) vs the TikTok usage-limit videos at 100K+. HN rewards evidence and skepticism, TikTok rewards relief.
- Specific counts read as evidence ("1,122 public GitHub files", "4x quota per token", "10-year-old CNN").
- Plain-voice, first-person essays can work at the top end ("I quit big tech to build with AI", "How to Write with an LLM") but first-person openers aren't a lift on their own (3.2% vs 2.9%).
