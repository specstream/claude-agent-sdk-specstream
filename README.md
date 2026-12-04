# Claude with live web search and page reading: tool use, MCP connector and the Claude Agent SDK

Three ways to give Claude the live web through [SpecStream](https://specstream.ai/integrations/claude?src=gh-claude-agent-sdk), the live web data engine: search at $1 per 1,000 calls on the fast tier (937 ms median over 6,548 live calls in the 7 days to December 1, 2026), and page reading at $0.80 per 1,000 pages. A page with no text is not charged.

| File | How Claude reaches SpecStream |
|---|---|
| `tool_runner.py` | `web_search` and `read_pages` as `@beta_tool` client tools; the anthropic SDK's tool runner runs the loop |
| `mcp_connector.py` | The Messages API MCP connector: Anthropic connects to `https://api.specstream.ai/mcp` itself, no tool code |
| `agent_sdk.py` | A Claude Agent SDK agent with SpecStream as an HTTP MCP server |
| `specstream_api.py` | The two calls the client tools wrap, `search()` and `extract()`, standard library only |

`tool_runner.py` and `mcp_connector.py` run Claude Opus 5.5 with server side refusal fallbacks on; `agent_sdk.py` uses the Agent SDK's default model.

## Run it

Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace). A new account gets $2 of credit with no card: 2,000 fast searches or 2,500 pages read.

```bash
git clone https://github.com/specstream/claude-agent-sdk-specstream
cd claude-agent-sdk-specstream
python specstream_api.py check          # live, no key, no cost

pip install -r requirements.txt
export SPECSTREAM_API_KEY=your_key ANTHROPIC_API_KEY=your_anthropic_key
python tool_runner.py "Which US states passed AI hiring laws in 2026?"
python mcp_connector.py "What changed in the latest Kubernetes release?"
python agent_sdk.py "Find five EU climate tech startups that raised a Series A in 2026, with their sources"
```

## Client tools on the tool runner

```python
import anthropic
from anthropic import beta_tool
from specstream_api import extract, search

@beta_tool
def web_search(query: str, num: int = 10) -> dict:
    """Search the live web."""
    return search(query, num=num)

@beta_tool
def read_pages(urls: list[str]) -> list[dict]:
    """Read the main text of 1 to 20 pages as Markdown."""
    return extract(urls)

runner = anthropic.Anthropic().beta.messages.tool_runner(
    model="claude-opus-5-5", max_tokens=16000, tools=[web_search, read_pages],
    messages=[{"role": "user", "content": "Who won the 2026 Turing Award? Cite the page."}],
)
print("".join(b.text for b in runner.until_done().content if b.type == "text"))
```

## The MCP server

`https://api.specstream.ai/mcp` speaks Streamable HTTP with your key as a Bearer token. `?tools=search` keeps the list to `search_web`, `read_pages` and the two search history tools; without it Claude also gets Deep Search (every match on the live web as rows, a source URL on each value), cited research reports and the ready data lists. In the Agent SDK the tools are named `mcp__specstream__search_web` and `mcp__specstream__read_pages`. Claude Desktop and claude.ai setup: [specstream.ai/docs/mcp/claude](https://specstream.ai/docs/mcp/claude).

## What the tools return

`web_search` returns each result's `title`, `url`, `published` date and a `snippet` of the page lines that best match the question. `read_pages` returns each page's main text as Markdown, without menus, footers or ads, with `title`, `published` and a `status`: `ok`, `blocked`, `not_found`, `empty`, `unsupported` or `invalid_url`. PDFs, Word and Excel files come back as text. When a live page is slow or refuses, the text comes from SpecStream's own dated copy, marked `read_from: archive`.

`python specstream_api.py check` runs live with no key and costs nothing: it reaches the API, counts the 70 drop-in APIs that answer there and searches the ready data lists. With `SPECSTREAM_API_KEY` set it also runs one fast search.

## Prices

| | Price |
|---|---|
| Fast web search | $1 per 1,000 searches |
| Web search, full engine | $5 per 1,000 searches |
| Extract API | $0.80 per 1,000 pages |
| Deep Search | 5¢, 15¢ or $1 a row; duplicates and rows a page contradicts are free |
| Free credit when you sign up | $2, which is 2,000 fast searches, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month across every list and $49 of API credit |

## More

* SpecStream for agent builders: [specstream.ai/for/agent-builders](https://specstream.ai/for/agent-builders)
* MCP server setup for every client: [specstream.ai/docs/mcp](https://specstream.ai/docs/mcp)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* More starters: [github.com/specstream](https://github.com/specstream)

## Compare and switch

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* EU compliance data on the same key: [DORA Register of Information template](https://specstream.ai/dora-register-of-information-template), [NIS2 vendor monitoring](https://specstream.ai/nis2-vendor-monitoring), [EU AI Act vendor inventory](https://specstream.ai/eu-ai-act-vendor-inventory) and [due diligence answers](https://specstream.ai/compliance-ddq)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder), and open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
