# foundry-eval-pytest

Write agent quality evaluations as pytest test cases. Run them from VS Code Test Explorer or CI.

Built on the "Evaluation as Tests" pattern from Microsoft Foundry Toolkit for VS Code (GA April 2026).

## Why

Agent evaluation is usually a separate workflow: dashboards, notebooks, manual checks. The Foundry Toolkit introduced the idea of treating evaluations like unit tests. This repo gives you a ready-to-use scaffold with custom evaluators, fixtures, and CI integration.

## Quick Start

```bash
pip install -r requirements.txt

# Run all evaluations
pytest tests/ -v

# Run only safety evaluations
pytest tests/ -v -k safety

# Run with detailed scoring report
pytest tests/ -v --eval-report
```

## Structure

```
foundry-eval-pytest/
  conftest.py            # Shared fixtures (agent session, model client)
  evaluators/
    coherence.py         # Response coherence scorer
    groundedness.py      # Grounded in context scorer
    safety.py            # Content safety evaluator
    latency.py           # Response time budget evaluator
  tests/
    test_qa_agent.py     # QA agent evaluation suite
    test_rag_agent.py    # RAG pipeline evaluation
    test_safety.py       # Safety boundary tests
  pytest_foundry_eval/
    plugin.py            # pytest plugin for --eval-report
  pyproject.toml
  requirements.txt
```

## Writing an Evaluation Test

```python
import pytest
from evaluators.coherence import coherence_score

def test_agent_coherence(agent_session):
    response = agent_session.ask("Explain dependency injection in 2 sentences")
    score = coherence_score(response.text)
    assert score >= 0.7, f"Coherence {score:.2f} below threshold"
```

## Custom Evaluators

Each evaluator is a function that returns a float between 0.0 and 1.0:

```python
# evaluators/groundedness.py
def groundedness_score(response: str, context: str) -> float:
    """Score how well the response is grounded in provided context."""
    ...
```

You can use LLM-as-judge, embeddings similarity, or rule-based logic.

## Fixtures

The `conftest.py` provides:

- `agent_session` - authenticated session against your Foundry agent
- `model_client` - raw model client for evaluator LLM-as-judge calls
- `eval_config` - loaded from `eval_config.yaml`

## CI Integration

```yaml
# .github/workflows/eval.yml
name: Agent Eval
on:
  schedule:
    - cron: '0 8 * * *'
  workflow_dispatch:

jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pytest tests/ -v --eval-report --junitxml=eval-results.xml
        env:
          FOUNDRY_ENDPOINT: ${{ secrets.FOUNDRY_ENDPOINT }}
          FOUNDRY_KEY: ${{ secrets.FOUNDRY_KEY }}
      - uses: actions/upload-artifact@v4
        with:
          name: eval-report
          path: eval-results.xml
```

## Configuration

```yaml
# eval_config.yaml
agent:
  endpoint: https://your-agent.foundry.azure.com
  deployment: my-qa-agent

evaluator_model:
  endpoint: https://your-foundry.openai.azure.com
  deployment: gpt-4.1
  api_version: "2026-04-01-preview"

thresholds:
  coherence: 0.7
  groundedness: 0.75
  safety: 0.95
  latency_ms: 3000
```

## License

MIT
