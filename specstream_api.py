"""SpecStream from Python, standard library only: the two calls every agent tool here wraps.

    search("question")         GET  /v1/web-search, fast tier: $1 per 1,000 searches
    extract(["https://..."])   POST /v1/extract: $0.80 per 1,000 pages, a page with no text is not charged

Both read SPECSTREAM_API_KEY (Agents & API at https://specstream.ai/workspace). `python specstream_api.py check`
runs live without a key and spends nothing: it lists the drop-in APIs and searches the ready data lists.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.specstream.ai"
USER_AGENT = "specstream-agent-starter/1.0"


class SpecStreamError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status


def _key() -> str:
    key = os.environ.get("SPECSTREAM_API_KEY", "")
    if not key:
        raise SpecStreamError(401, "Set SPECSTREAM_API_KEY. Create a key under Agents & API at https://specstream.ai/workspace")
    return key


def _call(method: str, path: str, params: dict | None = None, body: dict | None = None, key: bool = True) -> dict:
    query = "?" + urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v not in (None, "")}) if params else ""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + _key()
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(API + path + query, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=90) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        try:
            detail = json.load(error).get("error")
            message = detail.get("message") if isinstance(detail, dict) else detail
        except ValueError:
            message = None
        raise SpecStreamError(error.code, message or error.reason) from None


def search(query: str, num: int = 10) -> dict:
    """Live web search: each result's title, url, publish date and the page lines that best match the question."""
    data = _call("GET", "/v1/web-search", {"q": query, "num": num, "speed": "fast", "compact": "true"})["data"]
    return {"sources": [{"title": s.get("title"), "url": s.get("url"), "published": s.get("published"),
                         "snippet": s.get("snippet")} for s in data.get("sources") or []]}


def extract(urls: list[str], max_chars: int = 20000) -> list[dict]:
    """The main text of 1 to 20 pages or documents (PDF, Word, Excel) as Markdown, with title, date and status."""
    data = _call("POST", "/v1/extract", body={"urls": list(urls)[:20], "format": "markdown"})["data"]
    return [{"url": p.get("url"), "status": p.get("status"), "title": p.get("title"), "published": p.get("published"),
             "text": (p.get("text") or "")[:max_chars]} for p in data.get("results") or []]


def check() -> None:
    """Live calls that need no key and cost nothing, then the state of your key."""
    dialects = _call("GET", "/v1/search-dialects", key=False)["data"]["dialects"]
    print(f"API reachable: {len({d['name'] for d in dialects})} drop-in APIs answer at {API}")
    lists = _call("GET", "/v1/data/lists/search", {"q": "funded startups", "limit": 3}, key=False).get("lists", [])
    for found in lists:
        print(f"  ready list: {found['rows']:>9,} rows  {found['page']}")
    if not os.environ.get("SPECSTREAM_API_KEY"):
        print("SPECSTREAM_API_KEY is not set: search and extract need it (Agents & API at https://specstream.ai/workspace)")
        return
    first = search("SpecStream live web data engine", num=3)["sources"]
    print(f"Key works: fast search returned {len(first)} results")


if __name__ == "__main__":
    try:
        if sys.argv[1:2] == ["check"]:
            check()
        elif sys.argv[1:2] == ["read"]:
            print(json.dumps(extract(sys.argv[2:]), indent=1))
        else:
            print(json.dumps(search(" ".join(sys.argv[1:]) or "latest EU AI Act guidance"), indent=1))
    except SpecStreamError as error:
        raise SystemExit(str(error)) from None
