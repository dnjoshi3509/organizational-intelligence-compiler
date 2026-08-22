"""Runtime factory: select the runtime provider from environment variables.

The compiler pipeline and `oic.cli` never use this function directly during
V1; the user-facing entry point (Streamlit or CLI) calls `runtime_from_env()`
and passes the resulting `Runtime` to the orchestrator. The factory's only
job is to map configuration to a `StubRuntime`, `LLMRuntime(OpenAIProvider)`,
or another LLM provider while leaving the compiler unchanged (ADR-038).
"""

from __future__ import annotations

import os
from pathlib import Path

from .base import Runtime
from .llm import LLMRuntime
from .openai_provider import OpenAIProvider
from .stub import StubRuntime


def runtime_from_env(env: dict[str, str] | None = None) -> Runtime:
    """Return a `Runtime` implementation based on the environment.

    Defaults to the deterministic `StubRuntime` when:
    - `OIC_RUNTIME_PROVIDER` is unset,
    - it is set to `stub`, or
    - the required OpenAI configuration is missing.

    `openai` and `lmstudio` both use the same `OpenAIProvider` (LM Studio is
    just an OpenAI-compatible endpoint with a local `base_url`). No provider
    logic is duplicated or special-cased for LM Studio.
    """
    if env is None:
        env = dict(os.environ)

    provider = env.get("OIC_RUNTIME_PROVIDER", "stub").strip().lower()

    if provider == "stub" or not provider:
        return StubRuntime()

    if provider not in {"openai", "lmstudio"}:
        # Unknown provider is treated the same as an unconfigured one: the
        # deterministic stub is used so the application keeps working.
        return StubRuntime()

    api_key = env.get("OPENAI_API_KEY")
    base_url = env.get("OPENAI_BASE_URL")
    model = env.get("OIC_MODEL") or env.get("OPENAI_MODEL")

    if not model:
        # Missing model is not fatal; fall back to stub so the app keeps
        # working without an API key or explicit model selection.
        return StubRuntime()

    if provider == "openai" and not api_key:
        # OpenAI proper requires a real key.
        return StubRuntime()

    if provider == "lmstudio" and not base_url:
        # An OpenAI-compatible local endpoint cannot be reached without a
        # base_url. Without one, fall back to the stub.
        return StubRuntime()

    # LM Studio and other local OpenAI-compatible endpoints usually do not
    # require a real API key, but the OpenAI SDK requires a non-None value.
    # Use a placeholder only when the user did not provide one.
    return LLMRuntime(
        OpenAIProvider(
            model=model,
            api_key=api_key or "not-needed",
            base_url=base_url or None,
        )
    )


def _env_file_example() -> str:
    """Return an example `.env` configuration block."""
    return """# Deterministic stub (no API key or network needed)
OIC_RUNTIME_PROVIDER=stub

# OpenAI
OIC_RUNTIME_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
OIC_MODEL=gpt-4o-mini

# OpenAI-compatible local endpoint (e.g. LM Studio, vLLM, Ollama)
OIC_RUNTIME_PROVIDER=lmstudio
OPENAI_BASE_URL=http://localhost:1234/v1
OIC_MODEL=qwen2.5-7b-instruct
# OPENAI_API_KEY=not-needed-for-local  # omit or set to a dummy value
"""
