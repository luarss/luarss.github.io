#!/usr/bin/env python3
"""Turn results/treg-*.json snapshots into a daily state brief.

No deps, no network. Reports a state per target query, how long each state has
held, and one suggested action type per query. It never writes site prose.
Writes briefs/<latest snapshot date>.md. Run locally:
    python aeo/brief.py
"""

import json
import re
from pathlib import Path

from _common import AEO_DIR, RESULTS_DIR

BRIEFS_DIR = AEO_DIR / "briefs"
SNAPSHOT_PATTERN = re.compile(r"treg-(\d{4}-\d{2}-\d{2})\.json$")
ERROR = "error"
STATE_ORDER = ["memory", "retrieved_absent", "owned_cited", "named", "cited"]
CONTROL_QUERY = "shui song luar"
WINDOW_SNAPSHOTS = 3
GAP_HELD_SNAPSHOTS = 7
MOVED_UP_SNAPSHOTS = 3
ACTIONS = {
    "memory": "check that off-site pages engines train on link to luarss.dev",
    "retrieved_absent": "check the page exists and is indexed (Bing/IndexNow)",
    "owned_cited": "add or check a link from the cited owned page to luarss.dev",
    "named": "make the relevant luarss.dev page citable (title/description match the question)",
    "cited": "none, keep",
    ERROR: "rerun; no usable runs this snapshot",
}


def state_rank(state):
    return STATE_ORDER.index(state)


def classify_run(run):
    if run.get("error"):
        return ERROR
    if run.get("cited"):
        return "cited"
    if run.get("mentioned"):
        return "named"
    if run.get("owned_cited"):
        return "owned_cited"
    if run.get("retrieved"):
        return "retrieved_absent"
    return "memory"


def query_state(run_states):
    ranked = sorted((state for state in run_states if state != ERROR), key=state_rank)
    if not ranked:
        return ERROR
    for state in set(ranked):
        if ranked.count(state) * 2 > len(ranked):
            return state
    return ranked[(len(ranked) - 1) // 2]


def run_from_old_answer(answer):
    return {
        "answer": None,
        "sources": answer.get("sources") or [],
        "retrieved": bool(answer.get("sources")),
        "cited": bool(answer.get("cited")),
        "owned_cited": False,
        "mentioned": bool(answer.get("mentioned")),
        "error": answer.get("error"),
    }


def normalize_answers(snapshot):
    if "schema_version" in snapshot:
        return snapshot.get("answers", [])
    return [
        {"query": answer["query"], "target_kind": answer.get("target_kind"), "runs": [run_from_old_answer(answer)]}
        for answer in snapshot.get("answers", [])
    ]


def summarize_query(answer):
    run_states = [classify_run(run) for run in answer.get("runs", [])]
    counted = [state for state in run_states if state != ERROR]
    return {
        "query": answer["query"],
        "target_kind": answer.get("target_kind") or "-",
        "run_states": run_states,
        "state": query_state(run_states),
        "cited_runs": counted.count("cited"),
        "counted_runs": len(counted),
        "memory_runs": count_memory_runs(answer.get("runs", [])),
    }


def count_memory_runs(runs):
    return sum(1 for run in runs if not run.get("error") and not run.get("retrieved"))


def merge_window(snapshots):
    earlier_runs = {}
    for snapshot in snapshots[:-1]:
        for answer in normalize_answers(snapshot):
            earlier_runs.setdefault(answer["query"], []).extend(answer.get("runs", []))
    latest_answers = normalize_answers(snapshots[-1])
    merged = [
        {**answer, "runs": earlier_runs.get(answer["query"], []) + answer.get("runs", [])}
        for answer in latest_answers
    ]
    return {"schema_version": 2, "answers": merged}


def window_snapshots(snapshots, size=WINDOW_SNAPSHOTS):
    return [merge_window(snapshots[max(0, end - size):end]) for end in range(1, len(snapshots) + 1)]


def summarize_snapshot(snapshot):
    summaries = (summarize_query(answer) for answer in normalize_answers(snapshot))
    return {summary["query"]: summary for summary in summaries}


def state_history(snapshot_summaries, query):
    return [summaries[query]["state"] if query in summaries else None for summaries in snapshot_summaries]


def held_count(states):
    current = states[-1]
    count = 0
    for state in reversed(states):
        if state != current:
            break
        count += 1
    return count


def is_ranked(state):
    return state in STATE_ORDER


def has_gap_held(states):
    current = states[-1]
    return is_ranked(current) and current != "cited" and held_count(states) >= GAP_HELD_SNAPSHOTS


def has_moved_up(states):
    held = held_count(states)
    if held != MOVED_UP_SNAPSHOTS or len(states) <= held:
        return False
    before, current = states[-held - 1], states[-1]
    return is_ranked(before) and is_ranked(current) and state_rank(current) > state_rank(before)


def flags_for(states):
    flags = []
    if has_gap_held(states):
        flags.append("GAP_HELD")
    if has_moved_up(states):
        flags.append("MOVED_UP")
    return flags


def control_status(states):
    current = states[-1] if states else None
    previous = [state for state in states[:-1] if is_ranked(state)]
    if not is_ranked(current):
        return f"WARNING: control query {CONTROL_QUERY!r} has no usable runs in the latest snapshot."
    if previous:
        best = max(previous, key=state_rank)
        if state_rank(current) < state_rank(best):
            return (
                f"WARNING: control query {CONTROL_QUERY!r} fell from {best} to {current}. "
                "The engine or scraper likely changed, not the site."
            )
    return f"ok ({CONTROL_QUERY!r} is {current})"


def memory_rate(summaries):
    memory_runs = sum(summary["memory_runs"] for summary in summaries.values())
    counted_runs = sum(summary["counted_runs"] for summary in summaries.values())
    return memory_runs, counted_runs


def format_memory_rate(memory_runs, counted_runs):
    if not counted_runs:
        return "Memory rate: no non-error runs."
    return f"Memory rate: {memory_runs} of {counted_runs} non-error runs ({round(100 * memory_runs / counted_runs)}%)."


def changes_since_last(previous_summaries, latest_summaries):
    if previous_summaries is None:
        return ["No previous snapshot."]
    changes = []
    for query, summary in latest_summaries.items():
        if query not in previous_summaries:
            changes.append(f"{query}: new query ({summary['state']})")
        elif previous_summaries[query]["state"] != summary["state"]:
            changes.append(f"{query}: {previous_summaries[query]['state']} -> {summary['state']}")
    return changes or ["No state changes."]


def escape_cell(text):
    return str(text).replace("|", "\\|")


def table_row(summary, states):
    held = held_count(states)
    cells = [
        summary["query"],
        summary["target_kind"],
        summary["state"],
        f"cited {summary['cited_runs']} of {summary['counted_runs']}",
        f"{held} day{'s' if held != 1 else ''}",
        ", ".join(flags_for(states)) or "-",
        ACTIONS[summary["state"]],
    ]
    return "| " + " | ".join(escape_cell(cell) for cell in cells) + " |"


def render_table(snapshot_summaries):
    latest = snapshot_summaries[-1]
    lines = [
        "| query | kind | state | cited k of n | held | flags | suggested action |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for query, summary in latest.items():
        lines.append(table_row(summary, state_history(snapshot_summaries, query)))
    return lines


def render_brief(date, snapshot_summaries):
    latest = snapshot_summaries[-1]
    previous = snapshot_summaries[-2] if len(snapshot_summaries) > 1 else None
    lines = [
        f"# AEO brief {date} (ChatGPT via Treg, {len(snapshot_summaries)} snapshot(s), {WINDOW_SNAPSHOTS}-day window)",
        "",
        format_memory_rate(*memory_rate(latest)),
        "",
        f"Control: {control_status(state_history(snapshot_summaries, CONTROL_QUERY))}",
        "",
        "States, low to high: memory, retrieved_absent, owned_cited, named, cited.",
        "",
        *render_table(snapshot_summaries),
        "",
        "## Changes since last snapshot",
        "",
        *(f"- {change}" for change in changes_since_last(previous, latest)),
    ]
    return "\n".join(lines) + "\n"


def snapshot_date(path):
    match = SNAPSHOT_PATTERN.search(Path(path).name)
    return match.group(1) if match else None


def load_snapshots(results_dir):
    paths = sorted(path for path in Path(results_dir).glob("treg-*.json") if snapshot_date(path))
    snapshots = []
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            snapshots.append((snapshot_date(path), json.load(handle)))
    return snapshots


def write_brief(briefs_dir, date, text):
    briefs_dir.mkdir(exist_ok=True)
    path = briefs_dir / f"{date}.md"
    path.write_text(text, encoding="utf-8")
    return path


def main():
    snapshots = load_snapshots(RESULTS_DIR)
    if not snapshots:
        raise SystemExit("no treg snapshots in results/")
    windows = window_snapshots([snapshot for _, snapshot in snapshots])
    snapshot_summaries = [summarize_snapshot(window) for window in windows]
    latest_date = snapshots[-1][0]
    text = render_brief(latest_date, snapshot_summaries)
    control = control_status(state_history(snapshot_summaries, CONTROL_QUERY))
    if control.startswith("WARNING"):
        print(control)
    path = write_brief(BRIEFS_DIR, latest_date, text)
    print(f"wrote {path.relative_to(AEO_DIR.parent)}")


if __name__ == "__main__":
    main()
