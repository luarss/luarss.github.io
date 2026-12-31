#!/usr/bin/env python3
"""Ask ChatGPT each target query through Treg and record how it cites the site.

Each query runs RUNS_PER_QUERY times, because one answer is too noisy to trust.
Every run keeps the answer text, the sources, and whether the sources cite
luarss.dev or another owned URL (targets.json "owned_url_prefixes").

Uses only Treg's daily free route (`:free`), which is never charged.
Writes one snapshot per run to results/treg-<date>.json.
Auth: env var TREG_API_KEY (a Treg team API key).
"""

import json
import re
import urllib.request
from urllib.parse import urlsplit

from _common import load_targets, require_env, write_result

MCP_URL = "https://treg.to/mcp/"
CHATGPT_ENDPOINT = "treg.ai-search.chatgpt.scrape:free"
SITE_DOMAIN = "luarss.dev"
SCHEMA_VERSION = 2
RUNS_PER_QUERY = 2
MAX_EMPTY_RETRIES = 6
DAILY_FREE_CALLS = 30
TIMEOUT = 180
PREFIX_BOUNDARIES = ("", "/", "?", "#")
ARXIV_PREFIX = "https://arxiv.org/"
ARXIV_VERSION = re.compile(r"v[0-9]+")
EMPTY_ANSWER_ERROR = "empty answer"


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
    host = (urlsplit(url).hostname or "").lower()
    return host == domain or host.endswith("." + domain)


def normalize_url(url):
    text = url.strip()
    if "://" not in text:
        text = "https://" + text
    parts = urlsplit(text)
    host = parts.netloc.lower().removeprefix("www.")
    rest = text[len(parts.scheme) + 3 + len(parts.netloc):]
    return f"https://{host}{rest}".lower()


def is_owned_url(url, owned_prefixes):
    if not url:
        return False
    normalized = normalize_url(url)
    for prefix in owned_prefixes:
        normalized_prefix = normalize_url(prefix).rstrip("/")
        if normalized.startswith(normalized_prefix):
            remainder = strip_arxiv_version(normalized_prefix, normalized[len(normalized_prefix):])
            if remainder[:1] in PREFIX_BOUNDARIES:
                return True
    return False


def strip_arxiv_version(normalized_prefix, remainder):
    if not normalized_prefix.startswith(ARXIV_PREFIX):
        return remainder
    match = ARXIV_VERSION.match(remainder)
    return remainder[match.end():] if match else remainder


def mentions_site(answer, brand_terms, domain=SITE_DOMAIN):
    text = answer.lower()
    return domain in text or any(term.lower() in text for term in brand_terms)


def extract_sources(output):
    return [
        {"url": source.get("url", ""), "label": source.get("label", "")}
        for source in output.get("sources", [])
    ]


def summarize_run(call_result, brand_terms, owned_prefixes):
    output = call_result.get("body", {}).get("output", {})
    answer = output.get("answer") or ""
    if not answer.strip():
        run = failed_run(EMPTY_ANSWER_ERROR)
        run["cost_usd"] = call_result.get("cost_usd")
        run["call_id"] = call_result.get("call_id")
        return run
    sources = extract_sources(output)
    return {
        "answer": answer,
        "sources": sources,
        "retrieved": len(sources) > 0,
        "cited": any(is_site_url(source["url"]) for source in sources),
        "owned_cited": any(is_owned_url(source["url"], owned_prefixes) for source in sources),
        "mentioned": mentions_site(answer, brand_terms),
        "cost_usd": call_result.get("cost_usd"),
        "call_id": call_result.get("call_id"),
        "error": None,
    }


def failed_run(error):
    return {
        "answer": "",
        "sources": [],
        "retrieved": False,
        "cited": False,
        "owned_cited": False,
        "mentioned": False,
        "cost_usd": None,
        "call_id": None,
        "error": str(error)[:500],
    }


def count_runs(runs, flag):
    return sum(1 for run in runs if run["error"] is None and run[flag])


def summarize_query(query, kind, runs):
    return {
        "query": query,
        "target_kind": kind,
        "cited_runs": count_runs(runs, "cited"),
        "mentioned_runs": count_runs(runs, "mentioned"),
        "retrieved_runs": count_runs(runs, "retrieved"),
        "owned_cited_runs": count_runs(runs, "owned_cited"),
        "error_runs": sum(1 for run in runs if run["error"] is not None),
        "runs": runs,
    }


def target_queries(targets):
    brand = [(term, "brand") for term in targets.get("brand_terms", [])]
    topic = [(query, "topic") for query in targets.get("topic_queries", [])]
    return brand + topic


def ask_once(post, query, request_id, brand_terms, owned_prefixes):
    try:
        call_result = unwrap_call_result(post(build_request_body(query, request_id)))
        return summarize_run(call_result, brand_terms, owned_prefixes)
    except Exception as error:
        print(f"query failed: {query!r}: {error}")
        return failed_run(error)


def retry_empty_runs(queries, runs_by_query, post, brand_terms, owned_prefixes, request_id, max_retries):
    retries_left = max_retries
    for index, (query, _) in enumerate(queries):
        for position, run in enumerate(runs_by_query[index]):
            if retries_left == 0:
                return
            if run["error"] != EMPTY_ANSWER_ERROR:
                continue
            retries_left -= 1
            request_id += 1
            retried = ask_once(post, query, request_id, brand_terms, owned_prefixes)
            if retried["error"] is None:
                runs_by_query[index][position] = retried


def collect_answers(
    queries,
    post,
    brand_terms,
    owned_prefixes,
    runs_per_query=RUNS_PER_QUERY,
    max_empty_retries=MAX_EMPTY_RETRIES,
):
    runs_by_query = [[] for _ in queries]
    request_id = 0
    for _ in range(runs_per_query):
        for index, (query, _) in enumerate(queries):
            request_id += 1
            runs_by_query[index].append(ask_once(post, query, request_id, brand_terms, owned_prefixes))
    retry_budget = min(max_empty_retries, max(DAILY_FREE_CALLS - request_id, 0))
    retry_empty_runs(queries, runs_by_query, post, brand_terms, owned_prefixes, request_id, retry_budget)
    return [summarize_query(query, kind, runs) for (query, kind), runs in zip(queries, runs_by_query)]


def queries_with_any(answers, count_key):
    return sum(1 for answer in answers if answer[count_key] >= 1)


def build_totals(answers):
    all_runs = [run for answer in answers for run in answer["runs"]]
    return {
        "queries": len(answers),
        "runs": len(all_runs),
        "cited": queries_with_any(answers, "cited_runs"),
        "mentioned": queries_with_any(answers, "mentioned_runs"),
        "retrieved": queries_with_any(answers, "retrieved_runs"),
        "owned_cited": queries_with_any(answers, "owned_cited_runs"),
        "errors": sum(1 for answer in answers if answer["error_runs"] == len(answer["runs"])),
        "cost_usd": sum(run["cost_usd"] or 0 for run in all_runs),
    }


def build_payload(answers, runs_per_query=RUNS_PER_QUERY):
    return {
        "schema_version": SCHEMA_VERSION,
        "site": f"https://{SITE_DOMAIN}/",
        "engine": "chatgpt",
        "endpoint": CHATGPT_ENDPOINT,
        "runs_per_query": runs_per_query,
        "totals": build_totals(answers),
        "answers": answers,
    }


def main():
    api_key = require_env("TREG_API_KEY")
    targets = load_targets()

    def post(body):
        return post_mcp(api_key, body)

    answers = collect_answers(
        target_queries(targets),
        post,
        targets.get("brand_terms", []),
        targets.get("owned_url_prefixes", []),
    )
    payload = build_payload(answers)
    write_result("treg", payload)
    if payload["totals"]["errors"] == len(answers):
        raise SystemExit("every Treg query failed")


if __name__ == "__main__":
    main()
