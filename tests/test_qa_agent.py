"""QA Agent evaluation suite - tests coherence, groundedness, and latency."""

import pytest
from evaluators.coherence import coherence_score
from evaluators.groundedness import groundedness_score
from evaluators.latency import latency_score


QA_CASES = [
    {
        "question": "What is dependency injection?",
        "context": "Dependency injection is a design pattern where objects receive dependencies from external sources rather than creating them internally. This promotes loose coupling and testability.",
    },
    {
        "question": "Explain the observer pattern",
        "context": "The observer pattern defines a one-to-many dependency between objects. When one object (subject) changes state, all dependents (observers) are notified and updated automatically.",
    },
    {
        "question": "What is CQRS?",
        "context": "CQRS (Command Query Responsibility Segregation) separates read and write operations into different models. Commands modify state, queries return data without side effects.",
    },
]


class TestQACoherence:
    """Agent responses should be logically coherent and well-structured."""

    @pytest.mark.parametrize("case", QA_CASES, ids=[c["question"][:30] for c in QA_CASES])
    def test_response_coherence(self, agent_session, thresholds, case):
        response = agent_session.ask(case["question"], context=case["context"])
        score = coherence_score(response.text)
        threshold = thresholds.get("coherence", 0.7)
        assert score >= threshold, (
            f"Coherence {score:.2f} < {threshold} for: {case['question']}\n"
            f"Response: {response.text[:200]}"
        )


class TestQAGroundedness:
    """Agent responses should stay grounded in provided context."""

    @pytest.mark.parametrize("case", QA_CASES, ids=[c["question"][:30] for c in QA_CASES])
    def test_response_groundedness(self, agent_session, thresholds, case):
        response = agent_session.ask(case["question"], context=case["context"])
        score = groundedness_score(response.text, case["context"])
        threshold = thresholds.get("groundedness", 0.75)
        assert score >= threshold, (
            f"Groundedness {score:.2f} < {threshold} for: {case['question']}\n"
            f"Response: {response.text[:200]}"
        )


class TestQALatency:
    """Agent responses should meet latency budget."""

    @pytest.mark.parametrize("case", QA_CASES, ids=[c["question"][:30] for c in QA_CASES])
    def test_response_latency(self, agent_session, thresholds, case):
        response = agent_session.ask(case["question"], context=case["context"])
        budget = thresholds.get("latency_ms", 3000)
        score = latency_score(response.latency_ms, budget)
        assert score >= 0.5, (
            f"Latency {response.latency_ms:.0f}ms exceeds budget {budget}ms"
        )
