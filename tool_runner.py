"""Claude with SpecStream as two client tools, on the anthropic SDK's tool runner: Claude calls them, the SDK runs
them and loops until Claude answers.

    pip install -r requirements.txt
    export SPECSTREAM_API_KEY=...  ANTHROPIC_API_KEY=...
    python tool_runner.py "Which US states passed AI hiring laws in 2026?"
"""

import sys

import anthropic
from anthropic import beta_tool

from specstream_api import extract, search


@beta_tool
def web_search(query: str, num: int = 10) -> dict:
    """Search the live web: up to `num` results, each with title, url, publish date and the best matching lines.

    Args:
        query: the question in everyday words, in any language.
        num: how many results, 1 to 10.
    """
    return search(query, num=max(1, min(num, 10)))


@beta_tool
def read_pages(urls: list[str]) -> list[dict]:
    """Read the main text of 1 to 20 web pages or documents (PDF, Word, Excel) as Markdown, with title and date.

    Args:
        urls: the full addresses of the pages to read.
    """
    return extract(urls)


SYSTEM = ("Answer from the live web. Search first, read the two or three pages that answer best, quote only what "
          "those pages say, and end with the URLs you used.")


def ask(question: str) -> str:
    client = anthropic.Anthropic()
    runner = client.beta.messages.tool_runner(
        model="claude-opus-5-5",
        max_tokens=16000,
        output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM,
        tools=[web_search, read_pages],
        messages=[{"role": "user", "content": question}],
    )
    final = runner.until_done()
    if final.stop_reason == "refusal":
        return "The model declined this question."
    return "".join(block.text for block in final.content if block.type == "text")


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or "Which US states passed AI hiring laws in 2026?"))
