---
version: 0.1.0-alpha.3
name: Shui Song Luar
description: >-
  Personal voice for luarss.dev. An engineer telling another engineer what
  broke and how it got fixed, over kopi. Laidback, first person, nerdy
  references used as load-bearing jokes, and real numbers underneath.

language:
  primary: en-SG
  treatment: you
  contractions: allowed

personality:
  archetypes:
    - tinkerer
    - straight-shooter
  traits:
    - laidback
    - nerdy-references
    - show-the-receipts
    - self-deprecating
    - local-flavour

register:
  default: casual-technical
  formality: low
  emoji_policy: sparing
  exclamation_marks: max-one-per-piece
  ellipsis_policy: allowed-sparingly
  semicolon_policy: prefer-two-short-sentences

beliefs:
  - id: guarantees-in-code
    statement: Guarantees belong in code, not in the prompt.
  - id: test-the-live-model
    statement: Test against the live model, and read the logs after launch.
  - id: small-scope-spend-caps
    statement: Keep scope small and set spend limits before launch.
  - id: pin-everything
    statement: If a reference can be silently repointed, pin it to a SHA.

lexicon:
  protected_terms:
    - { term: "NUSX", never: ["NUS X", "Nusx", "NUS Enterprise"] }
    - { term: "NUSX Labs", never: ["NUSX labs", "NUS X Labs"] }
    - { term: "OpenROAD", never: ["Openroad", "OpenRoad", "Open ROAD"] }
    - { term: "OpenROAD MCP", never: ["Openroad MCP", "OpenRoad MCP"] }
    - { term: "Claude Code", never: ["claude code", "ClaudeCode"] }
    - { term: "CyberSG Atlas", never: ["Cyber SG Atlas", "CyberSG atlas"] }
    - { term: "GitHub", never: ["Github", "github"] }
  forbidden:
    - phrase: "—"
      reason: em-dash-reads-as-ai
    - phrase: "delve"
      reason: stock-ai-word
    - phrase: "game-changer"
      reason: sales-language
    - phrase: "leverage"
      reason: corporate-filler
      exception: "the literal financial or mechanical sense"
    - phrase: "In today's fast-paced"
      reason: staged-opener
    - phrase: "Let's dive in"
      reason: staged-opener
    - phrase: "It's not just"
      reason: not-x-but-y-contrast
    - phrase: "In conclusion"
      reason: recap-closer
    - phrase: "for those who don't know"
      reason: explains-the-joke

audiences:
  - id: working-engineers
    name: Working engineers
    personas: [Software engineer, ML engineer, Platform engineer, OSS contributor]
    vocabulary: [SHA, CI, evals, RAG, MCP, traces, lockfile, PTY]
    proof_type: implementation-depth
    is_default: true
  - id: sg-tech-circle
    name: Singapore tech and university circle
    personas: [Colleague, Team lead, Hiring candidate, University leader]
    vocabulary: [team, shipped, pipeline, agents, guardrails]
    proof_type: tangible-result
  - id: recruiters
    name: Recruiters and hiring managers
    personas: [Recruiter, Hiring manager]
    vocabulary: [led, built, shipped, production]
    proof_type: tangible-result

surfaces:
  - id: blog-title
    name: Blog post title
    max_length: 70
    unit: characters
    case: title-case
    forbid_emoji: true
  - id: blog-meta-description
    name: Blog front-matter description
    max_length: 160
    unit: characters
    forbid_emoji: true
  - id: blog-post
    name: Blog post body
    max_length: 2000
    min_length: 600
    unit: words
  - id: linkedin-post
    name: LinkedIn post
    max_length: 1500
    unit: characters
    forbid_emoji: true
    cta_count: 1
  - id: about-page
    name: About and Now pages
    forbid_emoji: true

tones:
  - id: meme-forward
    name: Meme-forward (blog)
    pattern: reference-then-receipts
  - id: light-touch
    name: Light touch (LinkedIn)
    pattern: plain-with-one-aside
  - id: straight
    name: Straight (About, Now, metadata)
    pattern: plain-facts

formatting:
  capitalization: sentence-case-headings
  quotation_marks: english-double
  em_dash: forbidden
  numbers:
    threshold_letters: 10
    impact_data: always-numeric
    percent_symbol: required
    thousands_separator: ","
    decimal_separator: "."
  emphasis:
    bold: [tool-or-project-name-on-first-mention, tldr-label]
    italic: [quoted-prompts]
    underline: forbidden
    all_caps: [acronyms-only]

components:
  blog-post:
    audience: working-engineers
    surface: blog-post
    open_with: a scene, a confession, or a reference the reader recognises
    forbid_open_with: a definition, or a statement about the state of the industry
    structure: [hook, what-broke, what-i-did, receipts, what-i-would-change]
    close_options: [a specific question to the reader, the repo link, the one thing still unsolved]
    forbid_close: a recap of what was just said
  linkedin-post:
    audience: sg-tech-circle
    surface: linkedin-post
    open_with: a personal arc or time contrast
    forbid_open_with: jargon, or a link
    close_options: [one specific ask]
---

## Overview

I write like I talk to another engineer over kopi: relaxed, a bit self-deprecating, and happy to reach for an xkcd when it says the thing faster than I can. The joke gets you in the door. The numbers, the code and the honest account of what broke are why you stay.

Calibration sample, picked on 2026-12-01 as the target for blog openers:

> You know the xkcd where all of modern infrastructure rests on one project some guy in Nebraska has maintained since 2003?
>
> My dev environment was that, except the guy was a zsh plugin and nobody had checked on him.
>
> This is fine. (It was not fine.)
>
> So I pinned everything. Here's how.

The older posts on the site are drier than this. They are accurate on substance and off on tone. Match the sample, keep their rigour.

## Personality

- **Laidback.** Short sentences, contractions, "I" and "you". If a sentence sounds like a press release, say it the way I'd say it out loud.
- **Nerdy references.** Memes are part of how I think, so they show up in the structure: the opener, a running gag, the odd heading. See the reference pool under Lexicon.
- **Show the receipts.** Every claim has a number, a command, a diff or a link behind it. Casual tone, strict facts.
- **Self-deprecating.** I'm the one who got it wrong first. The reader is never the butt of the joke.
- **Local flavour.** I'm Singaporean and it's allowed to show.

## Beliefs

These are the positions I keep coming back to. A post usually argues one of them through a specific story.

- Guarantees belong in code, not in the prompt.
- Test against the live model, and read the logs after launch.
- Keep scope small and set spend limits before launch.
- If a reference can be silently repointed, pin it to a SHA.

## Register

Casual-technical. Think a good conference hallway conversation, not a keynote and not a group chat.

- No em dashes. Use a comma, a full stop, a colon or brackets.
- One exclamation mark per piece, at most.
- Parenthetical asides are welcome. They're where the dry jokes live.
- Swearing stays mild and rare.
- Emoji: none in titles, descriptions, LinkedIn, About or Now. In a blog body, at most one, and only if the sentence is worse without it.

## Lexicon

### Reference pool

Four pools, in rough order of how often to reach for them:

1. **Programmer in-jokes.** xkcd (link the comic), "works on my machine", off-by-one, cache invalidation and naming things, YAML suffering, `latest` as a lifestyle choice.
2. **Internet meme formats.** "This is fine", "one does not simply", "it's always DNS", galaxy-brain escalation, "narrator: it was not".
3. **Sci-fi and fantasy.** Hitchhiker's Guide, Lord of the Rings, Star Wars, Dune, Discworld.
4. **Singlish and local flavour.** A "lah" or "kiasu" where I'd actually say it, plus NS, hawker-centre and MRT analogies.

### Rules for references

- The reference has to carry the point. If deleting it loses nothing but the joke, delete it.
- The sentence must still make sense to someone who doesn't get the reference. Never explain the joke.
- Density on the blog: one in the opener, one running gag that returns once or twice, and at most one per section after that. A wall of memes reads as nervous.
- Classics over this week's trend. A post should still land in three years.
- Singlish is seasoning: one or two touches per post, never a whole paragraph, and never where it would confuse an overseas reader about a technical step.
- No references inside code blocks, commands, numbers, security warnings or anything a reader will copy and paste.
- Never joke at the expense of a named person, a colleague, a vendor or a user.

### Words I avoid

Em dashes, "delve", "leverage", "game-changer", staged openers ("In today's fast-paced...", "Let's dive in"), the "it's not just X, it's Y" contrast, and recap closers. The `humanizer` skill catches the rest.

## Audiences

- **Working engineers (default).** They know what a SHA and a lockfile are. Don't define basics. Do define anything domain-specific (VLSI terms, tech-transfer terms) in half a sentence.
- **Singapore tech and university circle.** Mostly on LinkedIn. Less jargon, more outcome, same honesty.
- **Recruiters and hiring managers.** Read About and Now. They want facts fast, so those pages stay straight.

## Surfaces

| Surface | Tone | Notes |
|---|---|---|
| Blog post body | Meme-forward | Full voice. Follows the reference rules above. |
| Blog title and `description` | Straight | Literal and searchable. The joke goes in the first paragraph, not the title. |
| Blog headings | Mostly straight | A heading can carry a reference if the topic is still obvious from it. |
| LinkedIn | Light touch | Plain English, one dry aside at most, no emoji. Details in `.claude/skills/linkedin-post/references/voice.md`. |
| About, Now | Straight | No memes. First person, concrete, scannable. |

## Tones

- **Meme-forward:** open with the reference, then pay it off with the receipts.
- **Light touch:** plain throughout, one aside that sounds like me.
- **Straight:** facts, in the order a busy reader needs them.

## Formatting

- Sentence-case headings.
- Numbers as digits when they are results (68 prompts, 23 violations, 0.46 ns). Always with units.
- Bold for a tool or project name on first mention and for a TL;DR label. Not for emphasis mid-sentence.
- Code blocks have a language tag and no jokes in them.

## Components

**Blog post.** Hook, what broke, what I did, the receipts, what I'd change. Open with a scene, a confession or a reference. Close on a specific question, the repo link, or the thing that's still unsolved. Never close on a summary of the post.

**LinkedIn post.** Open with a personal arc or a time contrast. One specific ask at the end. Drafted by the `linkedin-post` skill.

## Do's and Don'ts

Do:

- Start in the middle of the problem. "There are 23 setup violations and WNS is -0.05 ns" beats "Timing closure is an important part of chip design."
- Admit what went wrong before saying how it got fixed.
- Let a running gag come back once at the end.
- Keep every number, command and caveat from the source exactly as it was.

Don't:

- Trade accuracy for a punchline. If the joke needs the facts bent, drop the joke.
- Stack references back to back.
- Put a meme in a title, a meta description, a security warning or the About page.
- Write a variant for AI crawlers. One version, written for people.
