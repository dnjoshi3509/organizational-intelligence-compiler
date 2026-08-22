"""OpenAI-compatible provider adapter for the LLM Runtime.

This is intentionally not an LM Studio-specific adapter: LM Studio, vLLM,
Ollama's OpenAI compatibility endpoint, and other local or hosted
OpenAI-compatible services are all supported by setting the `base_url`
configuration to the appropriate `/v1` endpoint. The runtime and compiler
remain unaware of which provider is behind that URL (ADR-038/ADR-039).
"""

from __future__ import annotations

import json
from typing import Any

from openai import OpenAI


class OpenAIProvider:
    """OpenAI SDK chat-completions wrapper exposing a provider-independent
    `generate_json(prompt, schema)` method.

    `generate_json` is the single method `LLMRuntime` calls; tests can mock
    this method directly without needing a live API.
    """

    def __init__(
        self,
        *,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate_json(self, prompt: str, schema: dict[str, Any]) -> dict[str, Any]:
        """Request a JSON object from the model matching `schema`.

        The prompt already contains the compiled ContextPackageIR and
        ExecutionSpecIR. The provider does not inspect, resolve, or
        augment organizational facts -- it only asks the model to emit a
        JSON object that the runtime will validate and coerce against the
        execution contract.
        """
        system_message = (
            "You are an agent runtime. You receive a compiled "
            "ContextPackageIR and ExecutionSpecIR and must produce a JSON "
            "object matching the schema below. Do not invent organizational "
            "facts that are not present in the ContextPackageIR. Respect the "
            "allowed_actions, prohibited_actions, escalation_rules, "
            "required_inputs, success_criteria, and output_schema from the "
            "ExecutionSpecIR. If a requested_action is prohibited, the "
            "result must reflect refusal.\n\nSchema:\n"
            + json.dumps(schema, indent=2)
        )
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if content is None:
            raise RuntimeError("OpenAI response contained no content.")
        return json.loads(content)
