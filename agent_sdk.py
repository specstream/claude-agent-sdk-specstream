"""A Claude Agent SDK agent with SpecStream's MCP server: the agent gets live web search, page reading and, without
`?tools=search`, Deep Search tables and research reports.

    pip install -r requirements.txt
    export SPECSTREAM_API_KEY=...  ANTHROPIC_API_KEY=...
    python agent_sdk.py "Find five EU climate tech startups that raised a Series A in 2026, with their sources"
"""

import asyncio
import os
import sys

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query


def options() -> ClaudeAgentOptions:
    key = os.environ.get("SPECSTREAM_API_KEY")
    if not key:
        raise SystemExit("Set SPECSTREAM_API_KEY. Create a key under Agents & API at https://specstream.ai/workspace")
    return ClaudeAgentOptions(
        system_prompt="Answer from the live web with the SpecStream tools and end with the URLs you used.",
        mcp_servers={"specstream": {"type": "http", "url": "https://api.specstream.ai/mcp?tools=search",
                                    "headers": {"Authorization": "Bearer " + key}}},
        allowed_tools=["mcp__specstream__search_web", "mcp__specstream__read_pages"],
        max_turns=12,
    )


async def main(prompt: str) -> None:
    async for message in query(prompt=prompt, options=options()):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage) and message.total_cost_usd is not None:
            print(f"\nModel cost of this run: ${message.total_cost_usd:.4f}")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Which US states passed AI hiring laws in 2026?"))
