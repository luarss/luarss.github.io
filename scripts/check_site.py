import json
import sys
import tomllib
from html.parser import HTMLParser
from pathlib import Path

REQUIRED_DEFAULT_SIGNAL = {"search": "yes", "ai-train": "no", "ai-input": "yes"}
TRAINING_BLOCKED_AGENTS = [
    "GPTBot",
    "anthropic-ai",
    "Google-Extended",
    "CCBot",
    "Bytespider",
    "Applebot-Extended",
    "Amazonbot",
]


class JsonLdCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside_json_ld = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self.inside_json_ld = True
            self.blocks.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self.inside_json_ld = False

    def handle_data(self, data):
        if self.inside_json_ld:
            self.blocks[-1] += data


def iter_nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from iter_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_nodes(child)


def is_person(node):
    node_type = node.get("@type")
    types = node_type if isinstance(node_type, list) else [node_type]
    return "Person" in types


def check_same_as(public_dir, expected_same_as):
    errors = []
    person_nodes_with_same_as = 0
    for page in sorted(public_dir.rglob("*.html")):
        collector = JsonLdCollector()
        collector.feed(page.read_text(encoding="utf-8"))
        for block in collector.blocks:
            try:
                document = json.loads(block)
            except json.JSONDecodeError as error:
                errors.append(f"{page}: invalid JSON-LD ({error})")
                continue
            for node in iter_nodes(document):
                if "sameAs" not in node:
                    continue
                person_nodes_with_same_as += 1
                if node["sameAs"] != expected_same_as:
                    errors.append(
                        f"{page}: {node.get('@type')} sameAs {node['sameAs']} != hugo.toml {expected_same_as}"
                    )
    if person_nodes_with_same_as == 0:
        errors.append("no JSON-LD node with sameAs found in the build")
    return errors, person_nodes_with_same_as


def parse_robots_groups(robots_text):
    groups = []
    current = None
    for raw_line in robots_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if current is None or current["rules"] or current["signals"] is not None:
                current = {"agents": [], "signals": None, "rules": []}
                groups.append(current)
            current["agents"].append(value)
        elif current is not None and key == "content-signal":
            current["signals"] = dict(
                pair.strip().split("=", 1) for pair in value.split(",") if "=" in pair
            )
        elif current is not None:
            current["rules"].append((key, value))
    return groups


def check_robots(robots_text):
    errors = []
    groups = parse_robots_groups(robots_text)
    groups_by_agent = {agent: group for group in groups for agent in group["agents"]}
    default_group = groups_by_agent.get("*")
    if default_group is None:
        errors.append("robots.txt has no 'User-agent: *' group")
    elif default_group["signals"] != REQUIRED_DEFAULT_SIGNAL:
        errors.append(
            f"robots.txt default Content-Signal is {default_group['signals']}, expected {REQUIRED_DEFAULT_SIGNAL}"
        )
    for group in groups:
        if group["signals"] is None:
            errors.append(f"robots.txt group {group['agents']} has no Content-Signal")
        elif group["signals"].get("ai-train") != "no":
            errors.append(f"robots.txt group {group['agents']} allows ai-train")
    for agent in TRAINING_BLOCKED_AGENTS:
        group = groups_by_agent.get(agent)
        if group is None or ("disallow", "/") not in group["rules"]:
            errors.append(f"robots.txt no longer disallows training crawler {agent}")
    if not any(line.lower().startswith("sitemap:") for line in robots_text.splitlines()):
        errors.append("robots.txt has no Sitemap line")
    return errors


def main():
    if len(sys.argv) != 3:
        print("usage: check_site.py <public_dir> <hugo.toml>", file=sys.stderr)
        return 2
    public_dir = Path(sys.argv[1])
    config = tomllib.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    expected_same_as = config["params"]["schema"]["sameAs"]

    same_as_errors, node_count = check_same_as(public_dir, expected_same_as)
    robots_path = public_dir / "robots.txt"
    robots_errors = (
        check_robots(robots_path.read_text(encoding="utf-8"))
        if robots_path.exists()
        else [f"{robots_path} missing"]
    )

    errors = same_as_errors + robots_errors
    for error in errors:
        print(f"::error::{error}")
    if errors:
        return 1
    print(f"ok: {node_count} JSON-LD sameAs nodes match hugo.toml; robots.txt Content Signals intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
