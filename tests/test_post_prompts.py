import re
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "hugo" / "content" / "posts"
PROMPTS_DIR = ROOT / "prompts"

# Posts dated before this predate the rule and are exempt.
ENFORCED_FROM = date(2026, 12, 10)

FRONT_MATTER = re.compile(r"\A(?:---\n(.*?)\n---|\+\+\+\n(.*?)\n\+\+\+)", re.S)


def front_matter(text):
    match = FRONT_MATTER.match(text)
    if not match:
        return {}
    block = match.group(1) if match.group(1) is not None else match.group(2)
    fields = {}
    for line in block.splitlines():
        field = re.match(r"^([A-Za-z_]+)\s*[:=]\s*(.*?)\s*$", line)
        if field:
            fields[field.group(1)] = field.group(2).strip("'\"")
    return fields


def post_slug(path):
    return path.parent.name if path.stem == "index" else path.stem


def post_date(fields):
    match = re.match(r"(\d{4})-(\d{2})-(\d{2})", fields.get("date", ""))
    return date(*map(int, match.groups())) if match else None


def problems(path, fields, prompts_dir):
    """Reasons this post breaks the prompts rule; empty when it is fine."""
    posted = post_date(fields)
    if posted is None:
        return ["missing or unparseable 'date'"]
    if posted < ENFORCED_FROM:
        return []
    flag = fields.get("ai_assisted", "").lower()
    if flag not in ("true", "false"):
        return ["set 'ai_assisted' to true or false in the front matter"]
    if flag == "false":
        return []
    log = prompts_dir / f"{post_slug(path)}.md"
    if not log.is_file() or not log.read_text().strip():
        return [f"ai_assisted is true but prompts/{log.name} is missing or empty"]
    return []


class ProblemsTest(unittest.TestCase):
    def setUp(self):
        import tempfile

        self.tmp = Path(tempfile.mkdtemp())
        self.path = Path("hugo/content/posts/new-post.md")

    def check(self, **fields):
        return problems(self.path, fields, self.tmp)

    def test_old_post_is_exempt(self):
        self.assertEqual(self.check(date="2026-11-12"), [])

    def test_new_post_needs_flag(self):
        self.assertTrue(self.check(date="2026-12-11"))

    def test_hand_written_needs_no_log(self):
        self.assertEqual(self.check(date="2026-12-11", ai_assisted="false"), [])

    def test_ai_assisted_without_log_fails(self):
        self.assertTrue(self.check(date="2026-12-11", ai_assisted="true"))

    def test_ai_assisted_with_empty_log_fails(self):
        (self.tmp / "new-post.md").write_text("  \n")
        self.assertTrue(self.check(date="2026-12-11", ai_assisted="true"))

    def test_ai_assisted_with_log_passes(self):
        (self.tmp / "new-post.md").write_text("## Prompt 1\nWrite a post.\n")
        self.assertEqual(self.check(date="2026-12-11", ai_assisted="true"), [])

    def test_parses_yaml_and_toml(self):
        self.assertEqual(front_matter("---\ndate: 2026-12-11\n---\nbody")["date"], "2026-12-11")
        self.assertEqual(front_matter("+++\ndate = '2026-12-11T01:00:00Z'\n+++\n")["date"], "2026-12-11T01:00:00Z")


class PostsHavePromptsTest(unittest.TestCase):
    def test_every_post_follows_the_prompts_rule(self):
        failures = []
        for path in sorted(POSTS_DIR.rglob("*.md")):
            if path.name == "_index.md":
                continue
            for reason in problems(path, front_matter(path.read_text()), PROMPTS_DIR):
                failures.append(f"{path.relative_to(ROOT)}: {reason}")
        self.assertFalse(
            failures,
            "No single-shot posts without prompts. Mark each post ai_assisted true/false; "
            "if true, record the prompts in prompts/<post-slug>.md.\n" + "\n".join(failures),
        )


if __name__ == "__main__":
    unittest.main()
