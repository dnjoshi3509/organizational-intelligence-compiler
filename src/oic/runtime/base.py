"""Replaceable runtime interface (Task 7.1).

Any runtime implementation -- the deterministic stub built in Phase 7, or a
future LLM-backed runtime (Phase 18 / "Phase 7" in WINDSURF.md's OpenAI
numbering) -- must implement this interface. The signature itself enforces
the runtime boundary: a `Runtime` receives only `ContextPackageIR` and
`ExecutionSpecIR`. It has no parameter through which an `OrganizationModel`,
raw YAML, or organizational resolution function could be passed.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ..models import ContextPackageIR, ExecutionSpecIR, RuntimeResult


@runtime_checkable
class Runtime(Protocol):
    def run(
        self,
        context: ContextPackageIR,
        execution: ExecutionSpecIR,
        *,
        requested_action: str | None = None,
    ) -> RuntimeResult:
        """Execute `execution` against `context` and return a structured
        `RuntimeResult` (an `AssessmentResultIR` plus deterministic events).

        `requested_action`, if given, simulates an externally-requested
        action (e.g. from a future agent loop) so prohibited/disallowed
        action enforcement can be exercised and observed.
        """
        ...
