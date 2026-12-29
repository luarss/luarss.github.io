#!/usr/bin/env python3
"""Ask ChatGPT each target query through Treg and record whether it cites the site.

Uses only Treg's daily free route (`:free`), which is never charged.
Writes one snapshot per run to results/treg-<date>.json.
Auth: env var TREG_API_KEY (a Treg team API key).
"""

import json
import urllib.request
from urllib.parse import urlparse

from _common import load_targets, require_env, write_result

MCP_URL = "https://treg.to/mcp/"
CHATGPT_ENDPOINT = "treg.ai-search.chatgpt.scrape:free"
SITE_DOMAIN = "luarss.dev"
TIMEOUT = 180


def build_request_body(query, request_id):
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "tools/call",
        "params": {
            "name": "call",
            "arguments": {"endpoint_id": CHATGPT_ENDPOINT, "params": {"q": query}},
        },
    }


def post_mcp(api_key, body):
    request = urllib.request.Request(
        MCP_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def unwrap_call_result(rpc_response):
    if "error" in rpc_response:
        raise RuntimeError(f"rpc error: {rpc_response['error']}")
    result = rpc_response["result"]
    text = result["content"][0]["text"]
    if result.get("isError"):
        raise RuntimeError(f"tool error: {text[:500]}")
    return json.loads(text)


def is_site_url(url, domain=SITE_DOMAIN):
    host = (urlparse(url).hostname or "").lower()
    return host == domain or host.endswith("." + domain)


def mentions_site(answer, brand_terms, domain=SITE_DOMAIN):
    text = answer.lower()
    return domain in text or any(term.lower() in text for term in brand_terms)


def summarize_answer(query, kind, call_result, brand_terms):
    output = call_result.get("body", {}).get("output", {})
    sources = [
        {"url": source.get("url", ""), "label": source.get("label", "")}
        for source in output.get("sources", [])
    ]
    return {
        "query": query,
        "target_kind": kind,
        "cited": any(is_site_url(source["url"]) for source in sources),
        "mentioned": mentions_site(output.get("answer", ""), brand_terms),
        "sources": sources,
        "cost_usd": call_result.get("cost_usd"),
        "call_id": call_result.get("call_id"),
        "error": None,
    }


def failed_answer(query, kind, error):
    return {
        "query": query,
        "target_kind": kind,
        "cited": False,
        "mentioned": False,
        "sources": [],
        "cost_usd": None,
        "call_id": None,
        "error": str(error)[:500],
    }


def target_queries(targets):
    brand = [(term, "brand") for term in targets.get("brand_terms", [])]
    topic = [(query, "topic") for query in targets.get("topic_queries", [])]
    return brand + topic


def build_payload(answers):
    return {
        "site": f"https://{SITE_DOMAIN}/",
        "engine": "chatgpt",
        "endpoint": CHATGPT_ENDPOINT,
        "totals": {
            "queries": len(answers),
            "cited": sum(answer["cited"] for answer in answers),
            "mentioned": sum(answer["mentioned"] for answer in answers),
            "errors": sum(answer["error"] is not None for answer in answers),
            "cost_usd": sum(answer["cost_usd"] or 0 for answer in answers),
        },
        "answers": answers,
    }


def main():
    api_key = require_env("TREG_API_KEY")
    targets = load_targets()
    brand_terms = targets.get("brand_terms", [])

    answers = []
    for request_id, (query, kind) in enumerate(target_queries(targets), start=1):
        try:
            call_result = unwrap_call_result(post_mcp(api_key, build_request_body(query, request_id)))
            answers.append(summarize_answer(query, kind, call_result, brand_terms))
        except Exception as error:
            print(f"query failed: {query!r}: {error}")
            answers.append(failed_answer(query, kind, error))

    payload = build_payload(answers)
    write_result("treg", payload)
    if payload["totals"]["errors"] == len(answers):
        raise SystemExit("every Treg query failed")


if __name__ == "__main__":
    main()
