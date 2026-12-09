import os
import subprocess
import unittest

PAIRED_PAGES = {"hugo/content/about.md", "hugo/content/now.md"}
SKIP_LABEL = "skip-about-now"
DEFAULT_BASE_REF = "origin/topic/hugo-dev"


def git(*args):
    result = subprocess.run(["git", *args], check=True, capture_output=True, text=True)
    return result.stdout


def changed_files(base_ref):
    merge_base = git("merge-base", base_ref, "HEAD").strip()
    return {line.strip() for line in git("diff", "--name-only", merge_base).splitlines() if line.strip()}


def unpaired_pages(files):
    touched = PAIRED_PAGES & files
    return touched if len(touched) == 1 else set()


class UnpairedPagesTest(unittest.TestCase):
    def test_only_about_changed_is_unpaired(self):
        self.assertEqual(unpaired_pages({"hugo/content/about.md"}), {"hugo/content/about.md"})

    def test_only_now_changed_is_unpaired(self):
        self.assertEqual(unpaired_pages({"hugo/content/now.md", "README.md"}), {"hugo/content/now.md"})

    def test_both_changed_is_paired(self):
        self.assertEqual(unpaired_pages(PAIRED_PAGES), set())

    def test_neither_changed_is_paired(self):
        self.assertEqual(unpaired_pages({"README.md"}), set())


class AboutNowChangeTogetherTest(unittest.TestCase):
    def test_about_and_now_change_together(self):
        labels = os.environ.get("PR_LABELS", "").split(",")
        if SKIP_LABEL in labels:
            self.skipTest(f"'{SKIP_LABEL}' label set on the PR")
        base_ref = os.environ.get("BASE_REF", DEFAULT_BASE_REF)
        lonely = unpaired_pages(changed_files(base_ref))
        if lonely:
            changed = next(iter(lonely))
            missing = next(iter(PAIRED_PAGES - lonely))
            self.fail(
                f"{changed} changed without {missing}. About and Now are updated together: "
                f"review {missing} in this change, or add the '{SKIP_LABEL}' label for a typo-level fix."
            )


if __name__ == "__main__":
    unittest.main()
