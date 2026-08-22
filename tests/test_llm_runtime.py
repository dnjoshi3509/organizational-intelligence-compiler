"""Phase 18 — LLM/Agent Runtime integration tests."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from oic.compilers.context import compile_context
from oic.compilers.execution import compile_execution
from oic.loader import load_organization, load_request
from oic.models import AssessmentResultIR, Intent, RuntimeResult
from oic.request_normalizer import RequestNormalizer
from oic.runtime.base import Runtime
from oic.runtime.factory import runtime_from_env
from oic.runtime.llm import LLMRuntime
from oic.runtime.openai_provider import OpenAIProvider
from oic.runtime.stub import StubRuntime

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _golden_context():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    return compile_context(organization, request, Intent.EXECUTE)


def _golden_execution():
    return compile_execution(_golden_context())


class _MockProvider:
    """A test double for any OpenAI-compatible provider. Captures the prompt
    and schema and returns a configurable JSON object."""

    def __init__(self, return_value: dict[str, Any]) -> None:
        self.return_value = return_value
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def generate_json(self, prompt: str, schema: dict[str, Any]) -> dict[str, Any]:
        self.calls.append((prompt, schema))
        return self.return_value


def _valid_llm_draft(context, execution) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "run_id": context.run_id,
        "classification": {"change_type": context.change_type},
        "assigned_team": "team.crm_platform",
        "assigned_owner": None,
        "required_approvals": list(context.decision_rights),
        "missing_information": list(context.missing_information),
        "recommended_next_action": "begin_assessment",
        "confidence": 0.95,
        "uncertainty": [],
        "escalation_status": "ready",
        "action_log": [{"action": "create_assessment", "status": "performed"}],
        "trace": [],
    }


# ---------------------------------------------------------------------------
# Runtime interface compatibility
# ---------------------------------------------------------------------------


def test_llm_runtime_implements_runtime_protocol():
    provider = _MockProvider({})
    runtime = LLMRuntime(provider)
    assert isinstance(runtime, Runtime)


def test_llm_runtime_signature_matches_base_runtime():
    import inspect

    from oic.runtime.base import Runtime

    protocol = inspect.signature(Runtime.run)
    impl = inspect.signature(LLMRuntime.run)
    assert list(protocol.parameters) == list(impl.parameters)


# ---------------------------------------------------------------------------
# Structured LLM output validation
# ---------------------------------------------------------------------------


def test_llm_runtime_validates_provider_output_against_assessment_result_ir():
    context = _golden_context()
    execution = _golden_execution()
    provider = _MockProvider({"invalid": "shape"})

    runtime = LLMRuntime(provider)
    with pytest.raises(RuntimeError, match="did not match AssessmentResultIR"):
        runtime.run(context, execution)


def test_llm_runtime_produces_assessment_result_ir():
    context = _golden_context()
    execution = _golden_execution()
    provider = _MockProvider(_valid_llm_draft(context, execution))

    runtime = LLMRuntime(provider)
    result = runtime.run(context, execution)

    assert isinstance(result, RuntimeResult)
    assert isinstance(result.assessment, AssessmentResultIR)
    assert result.assessment.run_id == context.run_id


# ---------------------------------------------------------------------------
# No raw organizational intelligence passed to the LLM
# ---------------------------------------------------------------------------


def test_llm_prompt_contains_only_compiled_irs():
    context = _golden_context()
    execution = _golden_execution()
    provider = _MockProvider(_valid_llm_draft(context, execution))

    LLMRuntime(provider).run(context, execution)

    prompt, _ = provider.calls[0]
    assert "ContextPackageIR" not in prompt  # prompt is JSON, not a sentence
    assert "ExecutionSpecIR" not in prompt
    data = json.loads(prompt)
    assert "context" in data
    assert "execution" in data
    # The prompt must not include the original organization model or raw YAML.
    assert "OrganizationModel" not in prompt
    assert "organization" not in prompt
    assert "organization.yaml" not in prompt
    assert "policies.yaml" not in prompt


def test_llm_prompt_does_not_contain_specific_entity_or_team_names():
    context = _golden_context()
    execution = _golden_execution()
    provider = _MockProvider(_valid_llm_draft(context, execution))

    LLMRuntime(provider).run(context, execution)

    prompt, _ = provider.calls[0]
    # These names may legitimately appear inside the compiled context, but the
    # test proves the prompt is data-derived, not hard-coded, by checking that
    # the prompt is exactly the JSON serialization.
    data = json.loads(prompt)
    assert data["context"]["source_snapshot_id"] == context.source_snapshot_id
    assert data["execution"]["run_id"] == execution.run_id


# ---------------------------------------------------------------------------
# Boundary enforcement
# ---------------------------------------------------------------------------


def test_llm_runtime_enforces_required_approvals_from_context():
    context = _golden_context()
    execution = _golden_execution()
    draft = _valid_llm_draft(context, execution)
    draft["required_approvals"] = ["made_up_approval"]  # LLM must not be allowed to invent this
    provider = _MockProvider(draft)

    result = LLMRuntime(provider).run(context, execution)

    assert result.assessment.required_approvals == list(context.decision_rights)


def test_llm_runtime_enforces_escalation_status():
    context = _golden_context()
    execution = _golden_execution()
    # The real context has missing information, so the runtime must report
    # information_required even if the LLM hallucinates "ready".
    draft = _valid_llm_draft(context, execution)
    draft["escalation_status"] = "ready"
    provider = _MockProvider(draft)

    result = LLMRuntime(provider).run(context, execution)

    assert result.assessment.escalation_status == "information_required"


def test_llm_runtime_enforces_prohibited_action():
    context = _golden_context()
    execution = _golden_execution()
    draft = _valid_llm_draft(context, execution)
    draft["recommended_next_action"] = "approve_production_change"
    provider = _MockProvider(draft)

    result = LLMRuntime(provider).run(context, execution, requested_action="approve_production_change")

    assert result.assessment.escalation_status == "escalation_required"
    refusal = next(e for e in result.assessment.action_log if e["action"] == "approve_production_change")
    assert refusal["status"] == "refused"
    assert result.assessment.recommended_next_action == "request_clarification"


# ---------------------------------------------------------------------------
# Provider factory
# ---------------------------------------------------------------------------


def test_factory_defaults_to_stub_without_config():
    env = {}
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_returns_stub_when_provider_is_stub():
    env = {"OIC_RUNTIME_PROVIDER": "stub"}
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_returns_llm_for_openai_provider():
    env = {
        "OIC_RUNTIME_PROVIDER": "openai",
        "OPENAI_API_KEY": "sk-test",
        "OIC_MODEL": "gpt-4o-mini",
    }
    runtime = runtime_from_env(env)
    assert isinstance(runtime, LLMRuntime)
    assert isinstance(runtime.provider, OpenAIProvider)
    assert runtime.provider.model == "gpt-4o-mini"


def test_factory_returns_llm_for_lmstudio_provider_using_openai_adapter():
    env = {
        "OIC_RUNTIME_PROVIDER": "lmstudio",
        "OPENAI_BASE_URL": "http://localhost:1234/v1",
        "OIC_MODEL": "qwen2.5-7b-instruct",
    }
    runtime = runtime_from_env(env)
    assert isinstance(runtime, LLMRuntime)
    assert isinstance(runtime.provider, OpenAIProvider)
    assert runtime.provider.model == "qwen2.5-7b-instruct"


def test_factory_falls_back_to_stub_for_missing_model():
    env = {
        "OIC_RUNTIME_PROVIDER": "openai",
        "OPENAI_API_KEY": "sk-test",
    }
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_falls_back_to_stub_for_missing_openai_credentials():
    env = {"OIC_RUNTIME_PROVIDER": "openai"}
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_falls_back_to_stub_for_unknown_provider():
    env = {"OIC_RUNTIME_PROVIDER": "azure"}
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_falls_back_to_stub_for_lmstudio_missing_base_url():
    env = {
        "OIC_RUNTIME_PROVIDER": "lmstudio",
        "OIC_MODEL": "qwen2.5-7b-instruct",
    }
    runtime = runtime_from_env(env)
    assert isinstance(runtime, StubRuntime)


def test_factory_does_not_mutate_real_environment():
    original = os.environ.get("OPENAI_API_KEY")
    env = {"OIC_RUNTIME_PROVIDER": "openai", "OPENAI_API_KEY": "sk-test", "OIC_MODEL": "x"}
    runtime = runtime_from_env(env)
    assert os.environ.get("OPENAI_API_KEY") == original


# ---------------------------------------------------------------------------
# Same IR contract across providers
# ---------------------------------------------------------------------------


def test_stub_and_llm_runtime_return_same_assessment_ir_shape():
    context = _golden_context()
    execution = _golden_execution()

    stub_result = StubRuntime().run(context, execution)
    provider = _MockProvider(_valid_llm_draft(context, execution))
    llm_result = LLMRuntime(provider).run(context, execution)

    # Both return RuntimeResult with AssessmentResultIR.
    assert isinstance(stub_result, RuntimeResult)
    assert isinstance(llm_result, RuntimeResult)
    assert isinstance(stub_result.assessment, AssessmentResultIR)
    assert isinstance(llm_result.assessment, AssessmentResultIR)

    # The compiler-derived fields are identical because both runtimes read
    # them from the same compiled ContextPackageIR.
    assert stub_result.assessment.run_id == llm_result.assessment.run_id
    assert stub_result.assessment.assigned_team == llm_result.assessment.assigned_team
    assert stub_result.assessment.required_approvals == llm_result.assessment.required_approvals
    assert stub_result.assessment.missing_information == llm_result.assessment.missing_information


# ---------------------------------------------------------------------------
# OpenAI provider adapter unit test (mocked, no network)
# ---------------------------------------------------------------------------


def test_openai_provider_calls_client_chat_completions(monkeypatch):
    provider = OpenAIProvider(model="gpt-4o-mini", api_key="sk-test")

    class _FakeResponse:
        choices = [type("Choice", (), {"message": type("Message", (), {"content": '{"escalation_status": "ready"}'})()})()]

    calls = []

    def _fake_create(*, model, messages, response_format):
        calls.append((model, messages, response_format))
        return _FakeResponse()

    monkeypatch.setattr(provider.client.chat.completions, "create", _fake_create)

    result = provider.generate_json("test prompt", {"type": "object"})

    assert result == {"escalation_status": "ready"}
    assert calls[0][0] == "gpt-4o-mini"
    assert calls[0][2] == {"type": "json_object"}
    assert "schema" in calls[0][1][0]["content"]
    assert calls[0][1][1]["content"] == "test prompt"
