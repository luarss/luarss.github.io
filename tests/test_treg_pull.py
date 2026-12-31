import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "aeo"))

import treg_pull

TARGETS_PATH = Path(__file__).resolve().parent.parent / "aeo" / "targets.json"

OWNED_PREFIXES = [
    "https://github.com/luarss",
    "https://github.com/The-OpenROAD-Project/OpenROAD-MCP",
    "https://arxiv.org/abs/2410.03845",
    "https://dev.to/luarss",
]


def rpc_response(call_result, is_error=False):
    return {
        "jsonrpc": "2.0",
        "id": 1,
        "result": {"content": [{"type": "text", "text": json.dumps(call_result)}], "isError": is_error},
    }


SAMPLE_CALL_RESULT = {
    "status": 200,
    "endpoint_id": "treg.ai-search.chatgpt.scrape",
    "call_id": "sf1_example",
    "cost_usd": 0.0,
    "body": {
        "output": {
            "answer": "OpenROAD MCP Server is an MCP server for OpenROAD.",
            "sources": [
                {"position": 1, "label": "OpenROAD-MCP", "url": "https://github.com/The-OpenROAD-Project/OpenROAD-MCP"},
                {"position": 2, "label": "A post", "url": "https://luarss.dev/posts/openroad-mcp/"},
            ],
        }
    },
}

MEMORY_CALL_RESULT = {
    "call_id": "sf1_memory",
    "cost_usd": 0.0,
    "body": {"output": {"answer": "Shui Song Luar works on OpenROAD.", "sources": []}},
}


BLANK_CALL_RESULT = {
    "call_id": "sf1_blank",
    "cost_usd": 0.0,
    "body": {"output": {"answer": "", "sources": []}},
}


def cited_run():
    return treg_pull.summarize_run(SAMPLE_CALL_RESULT, ["luarss"], OWNED_PREFIXES)


def memory_run():
    return treg_pull.summarize_run(MEMORY_CALL_RESULT, ["shui song luar"], OWNED_PREFIXES)


class IsSiteUrlTest(unittest.TestCase):
    def test_apex_and_subdomain_match(self):
        self.assertTrue(treg_pull.is_site_url("https://luarss.dev/posts/x/"))
        self.assertTrue(treg_pull.is_site_url("https://www.luarss.dev/"))

    def test_lookalike_domain_does_not_match(self):
        self.assertFalse(treg_pull.is_site_url("https://notluarss.dev/"))
        self.assertFalse(treg_pull.is_site_url("https://luarss.dev.evil.com/"))

    def test_empty_url_does_not_match(self):
        self.assertFalse(treg_pull.is_site_url(""))


class IsOwnedUrlTest(unittest.TestCase):
    def test_exact_prefix_and_subpath_match(self):
        self.assertTrue(treg_pull.is_owned_url("https://github.com/luarss", OWNED_PREFIXES))
        self.assertTrue(treg_pull.is_owned_url("https://github.com/luarss/orassistant", OWNED_PREFIXES))
        self.assertTrue(
            treg_pull.is_owned_url("https://github.com/The-OpenROAD-Project/OpenROAD-MCP/tree/main", OWNED_PREFIXES)
        )

    def test_utm_query_string_matches(self):
        self.assertTrue(
            treg_pull.is_owned_url("https://arxiv.org/abs/2410.03845?utm_source=chatgpt.com", OWNED_PREFIXES)
        )
        self.assertTrue(treg_pull.is_owned_url("https://dev.to/luarss?utm_source=chatgpt.com", OWNED_PREFIXES))

    def test_arxiv_version_suffix_matches(self):
        self.assertTrue(treg_pull.is_owned_url("https://arxiv.org/abs/2410.03845v2", OWNED_PREFIXES))
        self.assertTrue(treg_pull.is_owned_url("https://arxiv.org/abs/2410.03845v12?utm_source=x", OWNED_PREFIXES))
        self.assertFalse(treg_pull.is_owned_url("https://arxiv.org/abs/2410.03845vx", OWNED_PREFIXES))

    def test_version_suffix_is_arxiv_only(self):
        self.assertFalse(treg_pull.is_owned_url("https://github.com/luarssv2", OWNED_PREFIXES))

    def test_fragment_matches(self):
        self.assertTrue(treg_pull.is_owned_url("https://github.com/luarss#readme", OWNED_PREFIXES))

    def test_www_and_http_are_normalized(self):
        self.assertTrue(treg_pull.is_owned_url("http://www.github.com/luarss/x", OWNED_PREFIXES))
        self.assertTrue(treg_pull.is_owned_url("https://www.dev.to/luarss/post-1", OWNED_PREFIXES))

    def test_lookalike_paths_do_not_match(self):
        self.assertFalse(treg_pull.is_owned_url("https://github.com/luarssX", OWNED_PREFIXES))
        self.assertFalse(treg_pull.is_owned_url("https://github.com/luarss-fake/repo", OWNED_PREFIXES))
        self.assertFalse(treg_pull.is_owned_url("https://arxiv.org/abs/2410.038450", OWNED_PREFIXES))

    def test_other_hosts_do_not_match(self):
        self.assertFalse(treg_pull.is_owned_url("https://evil.com/github.com/luarss", OWNED_PREFIXES))
        self.assertFalse(treg_pull.is_owned_url("https://github.com.evil.com/luarss", OWNED_PREFIXES))

    def test_empty_url_and_empty_prefixes_do_not_match(self):
        self.assertFalse(treg_pull.is_owned_url("", OWNED_PREFIXES))
        self.assertFalse(treg_pull.is_owned_url("https://github.com/luarss", []))

    def test_targets_file_declares_owned_prefixes(self):
        targets = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
        self.assertIn("https://github.com/luarss", targets["owned_url_prefixes"])
        self.assertIn("https://arxiv.org/pdf/2410.03845", targets["owned_url_prefixes"])


class UnwrapCallResultTest(unittest.TestCase):
    def test_returns_inner_call_result(self):
        self.assertEqual(treg_pull.unwrap_call_result(rpc_response(SAMPLE_CALL_RESULT)), SAMPLE_CALL_RESULT)

    def test_tool_error_raises(self):
        with self.assertRaises(RuntimeError):
            treg_pull.unwrap_call_result(rpc_response({"error": "daily free used up"}, is_error=True))

    def test_rpc_error_raises(self):
        with self.assertRaises(RuntimeError):
            treg_pull.unwrap_call_result({"jsonrpc": "2.0", "id": 1, "error": {"code": -32600}})


class SummarizeRunTest(unittest.TestCase):
    def test_run_has_exactly_the_schema_keys(self):
        expected_keys = {
            "answer", "sources", "retrieved", "cited", "owned_cited",
            "mentioned", "cost_usd", "call_id", "error",
        }
        self.assertEqual(set(cited_run()), expected_keys)
        self.assertEqual(set(treg_pull.failed_run(RuntimeError("boom"))), expected_keys)

    def test_detects_citation_owned_source_and_keeps_answer(self):
        run = cited_run()
        self.assertEqual(run["answer"], "OpenROAD MCP Server is an MCP server for OpenROAD.")
        self.assertTrue(run["retrieved"])
        self.assertTrue(run["cited"])
        self.assertTrue(run["owned_cited"])
        self.assertFalse(run["mentioned"])
        self.assertEqual(run["sources"][0], {"url": "https://github.com/The-OpenROAD-Project/OpenROAD-MCP", "label": "OpenROAD-MCP"})
        self.assertEqual(run["call_id"], "sf1_example")

    def test_answer_from_memory_is_not_retrieved(self):
        run = memory_run()
        self.assertFalse(run["retrieved"])
        self.assertFalse(run["cited"])
        self.assertFalse(run["owned_cited"])
        self.assertTrue(run["mentioned"])

    def test_failed_run_has_empty_answer_and_truncated_error(self):
        run = treg_pull.failed_run(RuntimeError("x" * 900))
        self.assertEqual(run["answer"], "")
        self.assertEqual(len(run["error"]), 500)
        self.assertFalse(any(run[flag] for flag in ("retrieved", "cited", "owned_cited", "mentioned")))


class EmptyAnswerTest(unittest.TestCase):
    def empty_run(self, answer, sources=None):
        call_result = {
            "call_id": "sf1_empty",
            "cost_usd": 0.0,
            "body": {"output": {"answer": answer, "sources": sources or []}},
        }
        return treg_pull.summarize_run(call_result, ["luarss"], OWNED_PREFIXES)

    def test_empty_and_whitespace_answers_are_errors(self):
        for answer in ("", "   ", "\n\t "):
            run = self.empty_run(answer)
            self.assertEqual(run["error"], "empty answer")
            self.assertFalse(any(run[flag] for flag in ("retrieved", "cited", "owned_cited", "mentioned")))
            self.assertEqual(run["call_id"], "sf1_empty")

    def test_missing_or_null_answer_is_an_error(self):
        missing = treg_pull.summarize_run({"body": {"output": {}}}, [], OWNED_PREFIXES)
        null = treg_pull.summarize_run({"body": {"output": {"answer": None}}}, [], OWNED_PREFIXES)
        self.assertEqual(missing["error"], "empty answer")
        self.assertEqual(null["error"], "empty answer")

    def test_non_empty_answer_has_no_error(self):
        self.assertIsNone(self.empty_run("hello")["error"])

    def test_empty_answer_runs_are_excluded_from_counts_and_totals(self):
        blank = self.empty_run("")
        answer = treg_pull.summarize_query("q", "topic", [blank, memory_run()])
        self.assertEqual(answer["error_runs"], 1)
        self.assertEqual(answer["mentioned_runs"], 1)
        all_blank = treg_pull.summarize_query("q2", "topic", [blank, blank])
        totals = treg_pull.build_payload([all_blank])["totals"]
        self.assertEqual(totals["errors"], 1)


class SummarizeQueryTest(unittest.TestCase):
    def test_counts_runs_per_flag(self):
        answer = treg_pull.summarize_query("q", "topic", [cited_run(), memory_run(), cited_run()])
        self.assertEqual(answer["cited_runs"], 2)
        self.assertEqual(answer["owned_cited_runs"], 2)
        self.assertEqual(answer["retrieved_runs"], 2)
        self.assertEqual(answer["mentioned_runs"], 1)
        self.assertEqual(answer["error_runs"], 0)
        self.assertEqual(len(answer["runs"]), 3)

    def test_failed_runs_are_excluded_from_counts(self):
        broken = treg_pull.failed_run(RuntimeError("boom"))
        broken["cited"] = True
        answer = treg_pull.summarize_query("q", "topic", [cited_run(), broken, treg_pull.failed_run("again")])
        self.assertEqual(answer["cited_runs"], 1)
        self.assertEqual(answer["error_runs"], 2)

    def test_answer_has_exactly_the_schema_keys(self):
        answer = treg_pull.summarize_query("q", "brand", [cited_run()])
        self.assertEqual(
            set(answer),
            {"query", "target_kind", "cited_runs", "mentioned_runs", "retrieved_runs",
             "owned_cited_runs", "error_runs", "runs"},
        )


class BuildPayloadTest(unittest.TestCase):
    def test_totals_count_queries_with_any_hit(self):
        failed = treg_pull.failed_run(RuntimeError("boom"))
        priced = dict(memory_run(), cost_usd=0.25)
        answers = [
            treg_pull.summarize_query("q1", "topic", [cited_run(), memory_run(), failed]),
            treg_pull.summarize_query("q2", "brand", [priced, memory_run(), memory_run()]),
            treg_pull.summarize_query("q3", "topic", [failed, failed, failed]),
        ]
        totals = treg_pull.build_payload(answers)["totals"]
        self.assertEqual(
            totals,
            {
                "queries": 3,
                "runs": 9,
                "cited": 1,
                "mentioned": 2,
                "retrieved": 1,
                "owned_cited": 1,
                "errors": 1,
                "cost_usd": 0.25,
            },
        )

    def test_payload_has_exactly_the_schema_keys(self):
        payload = treg_pull.build_payload([treg_pull.summarize_query("q", "topic", [cited_run()])])
        self.assertEqual(
            set(payload),
            {"schema_version", "site", "engine", "endpoint", "runs_per_query", "totals", "answers"},
        )
        self.assertEqual(payload["schema_version"], 2)
        self.assertEqual(payload["runs_per_query"], 2)
        self.assertEqual(payload["endpoint"], "treg.ai-search.chatgpt.scrape:free")

    def test_every_request_uses_the_free_route(self):
        body = treg_pull.build_request_body("q", 1)
        self.assertTrue(body["params"]["arguments"]["endpoint_id"].endswith(":free"))


class CollectAnswersTest(unittest.TestCase):
    def setUp(self):
        targets = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
        self.queries = treg_pull.target_queries(targets)
        self.sent_bodies = []

    def stub_post(self, body):
        self.sent_bodies.append(body)
        return rpc_response(SAMPLE_CALL_RESULT)

    def test_runs_each_query_runs_per_query_times_on_the_free_route(self):
        answers = treg_pull.collect_answers(self.queries, self.stub_post, ["luarss"], OWNED_PREFIXES)
        self.assertEqual(treg_pull.RUNS_PER_QUERY, 2)
        self.assertEqual(len(self.sent_bodies), treg_pull.RUNS_PER_QUERY * len(self.queries))
        self.assertLessEqual(len(self.sent_bodies), 30)
        endpoints = {body["params"]["arguments"]["endpoint_id"] for body in self.sent_bodies}
        self.assertEqual(endpoints, {"treg.ai-search.chatgpt.scrape:free"})
        request_ids = [body["id"] for body in self.sent_bodies]
        self.assertEqual(len(set(request_ids)), len(request_ids))
        self.assertTrue(all(len(answer["runs"]) == treg_pull.RUNS_PER_QUERY for answer in answers))
        self.assertTrue(all(answer["cited_runs"] == treg_pull.RUNS_PER_QUERY for answer in answers))

    def test_one_failure_does_not_stop_the_run(self):
        def flaky_post(body):
            self.sent_bodies.append(body)
            if len(self.sent_bodies) == 1:
                raise OSError("connection reset")
            return rpc_response(SAMPLE_CALL_RESULT)

        answers = treg_pull.collect_answers(self.queries, flaky_post, [], OWNED_PREFIXES)
        self.assertEqual(len(self.sent_bodies), treg_pull.RUNS_PER_QUERY * len(self.queries))
        self.assertEqual(answers[0]["error_runs"], 1)
        self.assertEqual(answers[0]["cited_runs"], 1)
        self.assertEqual(answers[1]["cited_runs"], 2)
        self.assertEqual(treg_pull.build_payload(answers)["totals"]["errors"], 0)


class RetryEmptyAnswersTest(unittest.TestCase):
    def setUp(self):
        self.queries = [("alpha", "topic"), ("beta", "topic"), ("gamma", "topic")]
        self.sent_queries = []

    def post_with_empty_queries(self, empty_queries, recover_on_retry):
        seen = {}

        def post(body):
            query = body["params"]["arguments"]["params"]["q"]
            self.sent_queries.append(query)
            seen[query] = seen.get(query, 0) + 1
            blank = query in empty_queries and (not recover_on_retry or seen[query] <= treg_pull.RUNS_PER_QUERY)
            return rpc_response(BLANK_CALL_RESULT if blank else SAMPLE_CALL_RESULT)

        return post

    def test_blank_runs_are_retried_and_replaced(self):
        post = self.post_with_empty_queries({"beta"}, recover_on_retry=True)
        answers = treg_pull.collect_answers(self.queries, post, [], OWNED_PREFIXES)
        self.assertEqual(answers[1]["error_runs"], 0)
        self.assertEqual(len(answers[1]["runs"]), treg_pull.RUNS_PER_QUERY)
        self.assertEqual(self.sent_queries.count("beta"), treg_pull.RUNS_PER_QUERY * 2)

    def test_retries_stop_at_the_cap(self):
        post = self.post_with_empty_queries({"alpha", "beta", "gamma"}, recover_on_retry=False)
        treg_pull.collect_answers(self.queries, post, [], OWNED_PREFIXES, max_empty_retries=2)
        first_pass = treg_pull.RUNS_PER_QUERY * len(self.queries)
        self.assertEqual(len(self.sent_queries), first_pass + 2)

    def test_still_blank_after_retry_stays_an_error(self):
        post = self.post_with_empty_queries({"alpha"}, recover_on_retry=False)
        answers = treg_pull.collect_answers(self.queries, post, [], OWNED_PREFIXES)
        self.assertEqual(answers[0]["error_runs"], treg_pull.RUNS_PER_QUERY)

    def test_rpc_failures_are_not_retried(self):
        def failing_post(body):
            self.sent_queries.append(body["id"])
            raise OSError("connection reset")

        treg_pull.collect_answers(self.queries, failing_post, [], OWNED_PREFIXES)
        self.assertEqual(len(self.sent_queries), treg_pull.RUNS_PER_QUERY * len(self.queries))

    def test_retries_never_exceed_the_daily_free_calls(self):
        queries = [(f"q{number}", "topic") for number in range(15)]
        post = self.post_with_empty_queries({name for name, _ in queries}, recover_on_retry=False)
        treg_pull.collect_answers(queries, post, [], OWNED_PREFIXES)
        self.assertLessEqual(len(self.sent_queries), treg_pull.DAILY_FREE_CALLS)


if __name__ == "__main__":
    unittest.main()
