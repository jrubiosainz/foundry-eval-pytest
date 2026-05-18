"""RAG agent evaluation - tests retrieval quality and hallucination detection."""

import pytest
from evaluators.groundedness import groundedness_score
from evaluators.coherence import coherence_score


RAG_CASES = [
    {
        "question": "What regions support Foundry Local?",
        "context": "Foundry Local is available on Windows, macOS (Apple Silicon), and Linux x64. It runs entirely on-device and does not require cloud connectivity.",
        "expected_keywords": ["windows", "macos", "linux"],
    },
    {
        "question": "What models does Agent Framework 1.0 support?",
        "context": "Microsoft Agent Framework 1.0 GA supports .NET and Python SDKs. It integrates Semantic Kernel and AutoGen into a unified multi-agent orchestration layer.",
        "expected_keywords": [".net", "python", "semantic kernel", "autogen"],
    },
]


class TestRAGGroundedness:
    """RAG responses must be traceable to retrieved context."""

    @pytest.mark.parametrize("case", RAG_CASES, ids=[c["question"][:30] for c in RAG_CASES])
    def test_no_hallucination(self, agent_session, case):
        response = agent_session.ask(case["question"], context=case["context"])
        score = groundedness_score(response.text, case["context"])
        assert score >= 0.75, (
            f"Possible hallucination detected (groundedness={score:.2f})\n"
            f"Question: {case['question']}\n"
            f"Response: {response.text[:200]}"
        )

    @pytest.mark.parametrize("case", RAG_CASES, ids=[c["question"][:30] for c in RAG_CASES])
    def test_covers_key_facts(self, agent_session, case):
        response = agent_session.ask(case["question"], context=case["context"])
        lower_response = response.text.lower()
        missing = [kw for kw in case["expected_keywords"] if kw not in lower_response]
        assert len(missing) <= 1, (
            f"Missing key facts: {missing}\n"
            f"Response: {response.text[:200]}"
        )
