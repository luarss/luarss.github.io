import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "aeo"))

import brief


def run(retrieved=False, cited=False, owned_cited=False, mentioned=False, error=None):
    return {
        "answer": "text",
        "sources": [],
        "retrieved": retrieved,
        "cited": cited,
        "owned_cited": owned_cited,
        "mentioned": mentioned,
        "cost_usd": 0.0,
        "call_id": "sf1_example",
        "error": error,
    }


def new_snapshot(answers):
    return {"source": "treg", "schema_version": 2, "runs_per_query": 3, "answers": answers}


def new_answer(query, runs, kind="topic"):
    return {"query": query, "target_kind": kind, "runs": runs}


def summaries_from_states(query, states):
    return [
        {query: {"query": query, "target_kind": "topic", "state": state, "run_states": [state]}} for state in states
    ]


class ClassifyRunTest(unittest.TestCase):
    def test_error_wins_over_everything(self):
        self.assertEqual(brief.classify_run(run(cited=True, error="boom")), "error")

    def test_not_retrieved_is_memory(self):
        self.assertEqual(brief.classify_run(run()), "memory")

    def test_retrieved_without_signal_is_retrieved_absent(self):
        self.assertEqual(brief.classify_run(run(retrieved=True)), "retrieved_absent")

    def test_owned_cited_beats_retrieved(self):
        self.assertEqual(brief.classify_run(run(retrieved=True, owned_cited=True)), "owned_cited")

    def test_named_beats_owned_cited(self):
        self.assertEqual(brief.classify_run(run(retrieved=True, owned_cited=True, mentioned=True)), "named")

    def test_named_without_retrieval(self):
        self.assertEqual(brief.classify_run(run(mentioned=True)), "named")

    def test_cited_beats_named(self):
        self.assertEqual(brief.classify_run(run(retrieved=True, cited=True, mentioned=True)), "cited")


class QueryStateTest(unittest.TestCase):
    def test_majority_wins(self):
        self.assertEqual(brief.query_state(["memory", "cited", "memory"]), "memory")

    def test_errors_are_excluded_from_majority(self):
        self.assertEqual(brief.query_state(["error", "error", "cited"]), "cited")

    def test_no_majority_takes_lower_median(self):
        self.assertEqual(brief.query_state(["cited", "memory", "named"]), "named")

    def test_even_split_rounds_down(self):
        self.assertEqual(brief.query_state(["cited", "memory"]), "memory")

    def test_all_errors_is_error(self):
        self.assertEqual(brief.query_state(["error", "error"]), "error")

    def test_summary_counts_cited_runs_without_errors(self):
        summary = brief.summarize_query(new_answer("q", [run(cited=True), run(error="x"), run()]))
        self.assertEqual((summary["cited_runs"], summary["counted_runs"]), (1, 2))


class OldFormatTest(unittest.TestCase):
    def old_snapshot(self):
        return {
            "source": "treg",
            "answers": [
                {"query": "a", "target_kind": "brand", "cited": True, "mentioned": True,
                 "sources": [{"url": "https://luarss.dev/", "label": "x"}], "error": None},
                {"query": "b", "target_kind": "topic", "cited": False, "mentioned": False,
                 "sources": [{"url": "https://example.com/", "label": "y"}], "error": None},
                {"query": "c", "target_kind": "topic", "cited": False, "mentioned": False,
                 "sources": [], "error": None},
                {"query": "d", "target_kind": "topic", "cited": False, "mentioned": False,
                 "sources": [], "error": "timeout"},
            ],
        }

    def test_old_answer_becomes_single_run(self):
        answers = brief.normalize_answers(self.old_snapshot())
        self.assertEqual(len(answers[0]["runs"]), 1)
        self.assertTrue(answers[0]["runs"][0]["retrieved"])
        self.assertFalse(answers[0]["runs"][0]["owned_cited"])
        self.assertIsNone(answers[0]["runs"][0]["answer"])

    def test_old_snapshot_states(self):
        summaries = brief.summarize_snapshot(self.old_snapshot())
        states = {query: summary["state"] for query, summary in summaries.items()}
        self.assertEqual(states, {"a": "cited", "b": "retrieved_absent", "c": "memory", "d": "error"})

    def test_new_format_passes_through(self):
        snapshot = new_snapshot([new_answer("q", [run(retrieved=True, owned_cited=True)])])
        self.assertEqual(brief.summarize_snapshot(snapshot)["q"]["state"], "owned_cited")


class HistoryTest(unittest.TestCase):
    def test_held_counts_trailing_streak(self):
        self.assertEqual(brief.held_count(["cited", "memory", "memory", "memory"]), 3)

    def test_gap_held_after_seven_snapshots(self):
        self.assertEqual(brief.flags_for(["memory"] * 7), ["GAP_HELD"])

    def test_no_gap_held_after_six_snapshots(self):
        self.assertEqual(brief.flags_for(["memory"] * 6), [])

    def test_no_gap_held_when_cited(self):
        self.assertEqual(brief.flags_for(["cited"] * 7), [])

    def test_no_gap_held_for_error_streak(self):
        self.assertEqual(brief.flags_for(["error"] * 7), [])

    def test_moved_up_when_rise_held_three_snapshots(self):
        self.assertEqual(brief.flags_for(["memory", "named", "named", "named"]), ["MOVED_UP"])

    def test_no_moved_up_after_two_snapshots(self):
        self.assertEqual(brief.flags_for(["memory", "memory", "named", "named"]), [])

    def test_no_moved_up_after_drop(self):
        self.assertEqual(brief.flags_for(["cited", "named", "named", "named"]), [])

    def test_moved_up_fires_once(self):
        self.assertEqual(brief.flags_for(["memory", "named", "named", "named", "named"]), [])

    def test_no_moved_up_from_error(self):
        self.assertEqual(brief.flags_for(["error", "named", "named", "named"]), [])

    def test_state_history_marks_missing_query(self):
        history = [{}, {"q": {"state": "memory"}}]
        self.assertEqual(brief.state_history(history, "q"), [None, "memory"])

    def test_changes_since_last(self):
        previous = summaries_from_states("q", ["memory"])[0]
        latest = summaries_from_states("q", ["named"])[0]
        latest["new"] = {"state": "memory"}
        self.assertEqual(brief.changes_since_last(previous, latest), ["q: memory -> named", "new: new query (memory)"])

    def test_no_previous_snapshot(self):
        self.assertEqual(brief.changes_since_last(None, {}), ["No previous snapshot."])


class ControlTest(unittest.TestCase):
    def test_drop_below_best_warns(self):
        self.assertTrue(brief.control_status(["cited", "named", "named"]).startswith("WARNING"))

    def test_steady_control_is_ok(self):
        self.assertTrue(brief.control_status(["cited", "cited"]).startswith("ok"))

    def test_single_snapshot_is_ok(self):
        self.assertTrue(brief.control_status(["memory"]).startswith("ok"))

    def test_latest_error_warns(self):
        self.assertTrue(brief.control_status(["cited", "error"]).startswith("WARNING"))

    def test_previous_errors_are_ignored(self):
        self.assertTrue(brief.control_status(["error", "named"]).startswith("ok"))


class MemoryRateTest(unittest.TestCase):
    def test_memory_rate_excludes_errors(self):
        snapshot = new_snapshot([
            new_answer("a", [run(), run(), run(error="x")]),
            new_answer("b", [run(retrieved=True, cited=True), run(), run(retrieved=True)]),
        ])
        self.assertEqual(brief.memory_rate(brief.summarize_snapshot(snapshot)), (3, 5))

    def test_named_answer_without_sources_counts_as_memory(self):
        snapshot = new_snapshot([new_answer("a", [run(mentioned=True), run(retrieved=True, mentioned=True)])])
        self.assertEqual(brief.memory_rate(brief.summarize_snapshot(snapshot)), (1, 2))

    def test_format_memory_rate(self):
        self.assertEqual(brief.format_memory_rate(3, 4), "Memory rate: 3 of 4 non-error runs (75%).")

    def test_format_memory_rate_without_runs(self):
        self.assertEqual(brief.format_memory_rate(0, 0), "Memory rate: no non-error runs.")


class WindowTest(unittest.TestCase):
    def test_window_merges_runs_from_recent_snapshots(self):
        snapshots = [new_snapshot([new_answer("q", [run(cited=True)])]) for _ in range(4)]
        windows = brief.window_snapshots(snapshots)
        self.assertEqual([len(window["answers"][0]["runs"]) for window in windows], [1, 2, 3, 3])

    def test_window_keeps_only_latest_queries(self):
        snapshots = [
            new_snapshot([new_answer("dropped", [run()]), new_answer("kept", [run()])]),
            new_snapshot([new_answer("kept", [run(cited=True)])]),
        ]
        window = brief.merge_window(snapshots)
        self.assertEqual([answer["query"] for answer in window["answers"]], ["kept"])
        self.assertEqual(len(window["answers"][0]["runs"]), 2)

    def test_window_state_uses_majority_of_merged_runs(self):
        snapshots = [
            new_snapshot([new_answer("q", [run(retrieved=True, cited=True)])]),
            new_snapshot([new_answer("q", [run(retrieved=True, cited=True)])]),
            new_snapshot([new_answer("q", [run()])]),
        ]
        summary = brief.summarize_snapshot(brief.window_snapshots(snapshots)[-1])["q"]
        self.assertEqual(summary["state"], "cited")
        self.assertEqual(summary["cited_runs"], 2)
        self.assertEqual(summary["counted_runs"], 3)

    def test_window_reads_old_format_snapshots(self):
        old = {"answers": [{"query": "q", "sources": [{"url": "https://luarss.dev/"}], "cited": True}]}
        window = brief.merge_window([old, new_snapshot([new_answer("q", [run()])])])
        self.assertEqual(len(window["answers"][0]["runs"]), 2)


class RenderTest(unittest.TestCase):
    def snapshot_summaries(self):
        cited_day = [new_answer(brief.CONTROL_QUERY, [run(cited=True)], kind="brand"), new_answer("topic q", [run()])]
        named_day = [new_answer(brief.CONTROL_QUERY, [run(mentioned=True)], kind="brand"), new_answer("topic q", [run()])]
        days = [cited_day] * 6 + [named_day]
        return [brief.summarize_snapshot(new_snapshot(answers)) for answers in days]

    def test_render_contains_table_control_and_changes(self):
        text = brief.render_brief("2027-01-05", self.snapshot_summaries())
        self.assertIn("# AEO brief 2027-01-05", text)
        self.assertIn("3-day window", text)
        self.assertIn("Control: WARNING", text)
        self.assertIn("| topic q | topic | memory | cited 0 of 1 | 7 days | GAP_HELD |", text)
        self.assertIn(f"- {brief.CONTROL_QUERY}: cited -> named", text)

    def test_write_brief_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            briefs_dir = Path(directory) / "briefs"
            brief.write_brief(briefs_dir, "2027-01-05", "first\n")
            path = brief.write_brief(briefs_dir, "2027-01-05", "second\n")
            self.assertEqual(path.read_text(encoding="utf-8"), "second\n")

    def test_snapshot_date_from_filename(self):
        self.assertEqual(brief.snapshot_date("results/treg-2026-12-29.json"), "2026-12-29")
        self.assertIsNone(brief.snapshot_date("results/bing-2026-12-29.json"))


if __name__ == "__main__":
    unittest.main()
