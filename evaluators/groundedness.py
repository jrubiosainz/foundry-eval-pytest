"""Groundedness evaluator: scores how well a response stays grounded in provided context."""

from openai import AzureOpenAI

GROUNDEDNESS_PROMPT = """You are evaluating whether a response is grounded in the provided context.
A grounded response only makes claims that are supported by the context. Ungrounded responses add information not present in the context.

Context:
{context}

Response:
{response}

Rate groundedness from 1 to 5:
1 = Completely ungrounded, makes up information
3 = Partially grounded, some claims unsupported
5 = Fully grounded, all claims traceable to context

Return ONLY a single integer from 1 to 5."""


def groundedness_score(response: str, context: str, judge_client: AzureOpenAI = None, model: str = "gpt-4.1") -> float:
    """Score response groundedness from 0.0 to 1.0."""
    if judge_client:
        return _llm_judge_groundedness(response, context, judge_client, model)
    return _heuristic_groundedness(response, context)


def _heuristic_groundedness(response: str, context: str) -> float:
    """Token overlap heuristic for groundedness."""
    context_tokens = set(context.lower().split())
    response_tokens = set(response.lower().split())
    
    # Remove common stop words
    stop_words = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for", "of", "and", "or", "it", "this", "that"}
    context_tokens -= stop_words
    response_tokens -= stop_words

    if not response_tokens:
        return 0.0

    overlap = response_tokens & context_tokens
    coverage = len(overlap) / len(response_tokens)
    
    # Scale: 40%+ overlap is strong groundedness
    return min(1.0, coverage / 0.4)


def _llm_judge_groundedness(response: str, context: str, client: AzureOpenAI, model: str) -> float:
    """LLM-as-judge groundedness scoring."""
    result = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": GROUNDEDNESS_PROMPT.format(response=response, context=context)}],
        temperature=0.0,
        max_tokens=5,
    )
    try:
        rating = int(result.choices[0].message.content.strip())
        return (rating - 1) / 4.0
    except (ValueError, AttributeError):
        return 0.5
