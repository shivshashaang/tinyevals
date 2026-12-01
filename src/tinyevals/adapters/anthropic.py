from tinyevals.judge import Judge


def anthropic_judge(model: str, max_tokens: int = 300) -> Judge:
    """Return a `Judge` that sends each prompt to Claude and returns the reply text.

    Needs the optional extra: `pip install "tinyevals[anthropic]"`. The client reads
    credentials the usual way (e.g. `ANTHROPIC_API_KEY`). Models that think before
    answering may need a larger `max_tokens`.

    API errors and refusals raise inside the judge; `llm_judge` records them as a failed
    Grade ("judge error: ..."), so a run never stops because of them.
    """
    try:
        import anthropic
    except ImportError as exc:
        raise ImportError(
            "anthropic_judge needs the Anthropic SDK: pip install \"tinyevals[anthropic]\""
        ) from exc

    client = anthropic.Anthropic()

    def judge(prompt: str) -> str:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        if response.stop_reason == "refusal":
            raise RuntimeError(f"{model} refused to grade")
        text = "".join(block.text for block in response.content if block.type == "text")
        if not text and response.stop_reason == "max_tokens":
            raise RuntimeError(f"no text before max_tokens={max_tokens}; raise max_tokens")
        return text

    return judge
