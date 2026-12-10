# Post prompt logs

Rule: no single-shot blog posts without prompts.

Every post under `hugo/content/posts/` dated 2026-12-10 or later sets `ai_assisted` in its front matter.

- `ai_assisted: false` means you wrote it. Nothing else is needed.
- `ai_assisted: true` means an LLM wrote or substantially drafted it. Save every prompt you used, in order, in `prompts/<post-slug>.md`, where `<post-slug>` is the post's filename without `.md`.

Suggested shape:

```md
## Prompt 1
<the prompt, verbatim>

## Prompt 2
<follow-up, verbatim>
```

`tests/test_post_prompts.py` fails CI when a post breaks this. Posts dated before 2026-12-10 are exempt.
