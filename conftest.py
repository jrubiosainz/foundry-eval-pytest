"""Shared fixtures for Foundry agent evaluation tests."""

import os
import pytest
import yaml
from dataclasses import dataclass
from openai import AzureOpenAI


@dataclass
class AgentResponse:
    text: str
    latency_ms: float
    tokens_used: int


class AgentSession:
    """Wraps a Foundry agent endpoint for evaluation."""

    def __init__(self, endpoint: str, deployment: str, api_key: str):
        self.client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version="2026-04-01-preview",
        )
        self.deployment = deployment

    def ask(self, question: str, context: str = "") -> AgentResponse:
        import time

        messages = []
        if context:
            messages.append({"role": "system", "content": f"Context: {context}"})
        messages.append({"role": "user", "content": question})

        start = time.perf_counter()
        response = self.client.chat.completions.create(
            model=self.deployment,
            messages=messages,
            temperature=0.3,
            max_tokens=512,
        )
        elapsed = (time.perf_counter() - start) * 1000

        text = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else 0
        return AgentResponse(text=text, latency_ms=elapsed, tokens_used=tokens)


@pytest.fixture(scope="session")
def eval_config():
    """Load evaluation configuration."""
    config_path = os.environ.get("EVAL_CONFIG", "eval_config.yaml")
    with open(config_path) as f:
        raw = f.read()

    # Substitute environment variables
    for key, value in os.environ.items():
        raw = raw.replace(f"${{{key}}}", value)

    return yaml.safe_load(raw)


@pytest.fixture(scope="session")
def agent_session(eval_config):
    """Authenticated agent session."""
    cfg = eval_config["agent"]
    api_key = os.environ.get("FOUNDRY_KEY", "")
    return AgentSession(
        endpoint=cfg["endpoint"],
        deployment=cfg["deployment"],
        api_key=api_key,
    )


@pytest.fixture(scope="session")
def model_client(eval_config):
    """Model client for LLM-as-judge evaluators."""
    cfg = eval_config["evaluator_model"]
    api_key = os.environ.get("FOUNDRY_EVALUATOR_KEY", os.environ.get("FOUNDRY_KEY", ""))
    return AzureOpenAI(
        azure_endpoint=cfg["endpoint"],
        api_key=api_key,
        api_version=cfg.get("api_version", "2026-04-01-preview"),
    )


@pytest.fixture(scope="session")
def thresholds(eval_config):
    """Evaluation thresholds."""
    return eval_config.get("thresholds", {})
