"""Latency evaluator: checks response time against budget."""


def latency_score(latency_ms: float, budget_ms: float = 3000) -> float:
    """Score latency from 0.0 (way over budget) to 1.0 (well under budget).
    
    Returns 1.0 if latency <= 50% of budget.
    Returns 0.5 if latency == budget.
    Returns 0.0 if latency >= 2x budget.
    """
    if latency_ms <= budget_ms * 0.5:
        return 1.0
    if latency_ms >= budget_ms * 2:
        return 0.0
    
    # Linear interpolation
    if latency_ms <= budget_ms:
        # 0.5 to 1.0 range
        ratio = (budget_ms - latency_ms) / (budget_ms * 0.5)
        return 0.5 + (ratio * 0.5)
    else:
        # 0.0 to 0.5 range
        ratio = (budget_ms * 2 - latency_ms) / budget_ms
        return ratio * 0.5
