"""Claude with SpecStream's MCP server through the Messages API MCP connector: Anthropic connects to the server,
so there is no tool code and no loop on your side.

    export SPECSTREAM_API_KEY=...  ANTHROPIC_API_KEY=...
    python mcp_connector.py "What changed in the latest Kubernetes release?"

`?tools=search` lists only search_web, read_pages and the two search history tools. Drop it for every tool:
Deep Search tables, research reports, ready data lists and the browser.
"""

import os
import sys

import anthropic


def ask(question: str) -> str:
    key = os.environ.get("SPECSTREAM_API_KEY")
    if not key:
        raise SystemExit("Set SPECSTREAM_API_KEY. Create a key under Agents & API at https://specstream.ai/workspace")
    client = anthropic.Anthropic()
    reply = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        output_config={"effort": "medium"},
        betas=["mcp-client-2025-11-20", "server-side-fallback-2026-07-01"],
        fallbacks="default",
        mcp_servers=[{"type": "url", "url": "https://api.specstream.ai/mcp?tools=search", "name": "specstream",
                      "authorization_token": key}],
        tools=[{"type": "mcp_toolset", "mcp_server_name": "specstream"}],
        messages=[{"role": "user", "content": question + "\n\nAnswer from the live web and end with the URLs you used."}],
    )
    if reply.stop_reason == "refusal":
        return "The model declined this question."
    return "".join(block.text for block in reply.content if block.type == "text")


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or "What changed in the latest Kubernetes release?"))
