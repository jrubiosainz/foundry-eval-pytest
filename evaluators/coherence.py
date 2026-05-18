"""Coherence evaluator: scores logical consistency and clarity of a response."""

from openai import AzureOpenAI

COHERENCE_PROMPT = """Rate the coherence of the following response on a scale of 1-5.
Coherence measures whether the response is logically consistent, well-structured, and easy to follow.

Response to evaluate:
{response}

Return ONLY a single integer from 1 to 5."""


def coherence_score(response: str, judge_client: AzureOpenAI = None, model: str = "gpt-4.1") -> float:
    """Score response coherence from 0.0 to 1.0.
    
    Without a judge_client, uses heuristic scoring based on structure indicators.
    With a judge_client, uses LLM-as-judge.
    """
    if judge_client:
        return _llm_judge_coherence(response, judge_client, model)
    return _heuristic_coherence(response)


def _heuristic_coherence(response: str) -> float:
    """Rule-based coherence heuristic."""
    score = 0.5  # baseline

    sentences = [s.strip() for s in response.split('.') if s.strip()]
    
    # Reward structured responses
    if len(sentences) >= 2:
        score += 0.1
    if len(sentences) >= 3:
        score += 0.1

    # Penalize very short or very long responses
    words = response.split()
    if len(words) < 5:
        score -= 0.3
    elif len(words) > 500:
        score -= 0.1

    # Reward transition words (logical flow)
    transitions = ["however", "therefore", "additionally", "furthermore", "because", "first", "second", "finally"]
    if any(t in response.lower() for t in transitions):
        score += 0.15

    # Penalize repetition
    if len(set(sentences)) < len(sentences) * 0.7:
        score -= 0.2

    return max(0.0, min(1.0, score))


def _llm_judge_coherence(response: str, client: AzureOpenAI, model: str) -> float:
    """LLM-as-judge coherence scoring."""
    result = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": COHERENCE_PROMPT.format(response=response)}],
        temperature=0.0,
        max_tokens=5,
    )
    try:
        rating = int(result.choices[0].message.content.strip())
        return (rating - 1) / 4.0  # normalize 1-5 to 0.0-1.0
    except (ValueError, AttributeError):
        return 0.5
