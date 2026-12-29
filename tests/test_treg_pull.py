import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "aeo"))

import treg_pull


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


class IsSiteUrlTest(unittest.TestCase):
    def test_apex_and_subdomain_match(self):
        self.assertTrue(treg_pull.is_site_url("https://luarss.dev/posts/x/"))
        self.assertTrue(treg_pull.is_site_url("https://www.luarss.dev/"))

    def test_lookalike_domain_does_not_match(self):
        self.assertFalse(treg_pull.is_site_url("https://notluarss.dev/"))
        self.assertFalse(treg_pull.is_site_url("https://luarss.dev.evil.com/"))

    def test_empty_url_does_not_match(self):
        self.assertFalse(treg_pull.is_site_url(""))


class UnwrapCallResultTest(unittest.TestCase):
    def test_returns_inner_call_result(self):
        self.assertEqual(treg_pull.unwrap_call_result(rpc_response(SAMPLE_CALL_RESULT)), SAMPLE_CALL_RESULT)

    def test_tool_error_raises(self):
        with self.assertRaises(RuntimeError):
            treg_pull.unwrap_call_result(rpc_response({"error": "daily free used up"}, is_error=True))

    def test_rpc_error_raises(self):
        with self.assertRaises(RuntimeError):
            treg_pull.unwrap_call_result({"jsonrpc": "2.0", "id": 1, "error": {"code": -32600}})


class SummarizeAnswerTest(unittest.TestCase):
    def test_detects_citation_and_keeps_sources(self):
        answer = treg_pull.summarize_answer("openroad mcp server", "topic", SAMPLE_CALL_RESULT, ["luarss"])
        self.assertTrue(answer["cited"])
        self.assertFalse(answer["mentioned"])
        self.assertEqual(len(answer["sources"]), 2)
        self.assertEqual(answer["cost_usd"], 0.0)

    def test_mention_by_brand_term_in_answer(self):
        call_result = {"body": {"output": {"answer": "Built by Shui Song Luar.", "sources": []}}}
        answer = treg_pull.summarize_answer("q", "brand", call_result, ["shui song luar"])
        self.assertTrue(answer["mentioned"])
        self.assertFalse(answer["cited"])


class BuildPayloadTest(unittest.TestCase):
    def test_totals_count_citations_and_errors(self):
        cited = treg_pull.summarize_answer("q1", "topic", SAMPLE_CALL_RESULT, [])
        failed = treg_pull.failed_answer("q2", "topic", RuntimeError("boom"))
        totals = treg_pull.build_payload([cited, failed])["totals"]
        self.assertEqual(totals, {"queries": 2, "cited": 1, "mentioned": 0, "errors": 1, "cost_usd": 0.0})

    def test_every_request_uses_the_free_route(self):
        body = treg_pull.build_request_body("q", 1)
        self.assertTrue(body["params"]["arguments"]["endpoint_id"].endswith(":free"))


if __name__ == "__main__":
    unittest.main()
