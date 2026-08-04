"""Shared data models for dynamic semantic benchmarking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Tuple


@dataclass(frozen=True)
class TestCase:
    args: Tuple[Any, ...]
    expected: Any
    label: str = "case"


@dataclass(frozen=True)
class MetamorphicCase:
    args: Tuple[Any, ...]
    transform: Callable[[Any], Any]
    relation: Callable[[Any, Any], bool]
    label: str


@dataclass(frozen=True)
class Problem:
    problem_id: str
    prompt: str
    function_name: str
    public_tests: Tuple[TestCase, ...]
    hidden_tests: Tuple[TestCase, ...]
    metamorphic_tests: Tuple[MetamorphicCase, ...]
    reference_source: str
    reference_function: Callable[..., Any]
    tags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class ProblemVariant:
    variant_id: str
    source_problem_id: str
    prompt: str
    function_name: str
    public_tests: Tuple[TestCase, ...]
    hidden_tests: Tuple[TestCase, ...]
    metamorphic_tests: Tuple[MetamorphicCase, ...]
    reference_source: str
    reference_function: Callable[..., Any]
    transformation: str
    is_seed_surface: bool = False
    tags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Candidate:
    agent: str
    variant_id: str
    source: str


@dataclass
class EvaluationResult:
    agent: str
    variant_id: str
    source_problem_id: str
    transformation: str
    is_seed_surface: bool
    public_pass: bool
    hidden_pass: bool
    metamorphic_pass: bool
    all_pass: bool
    failures: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent": self.agent,
            "variant_id": self.variant_id,
            "source_problem_id": self.source_problem_id,
            "transformation": self.transformation,
            "is_seed_surface": self.is_seed_surface,
            "public_pass": self.public_pass,
            "hidden_pass": self.hidden_pass,
            "metamorphic_pass": self.metamorphic_pass,
            "all_pass": self.all_pass,
            "failures": self.failures,
        }


@dataclass
class AgentSummary:
    agent: str
    variants: int
    public_pass_rate: float
    hidden_pass_rate: float
    metamorphic_pass_rate: float
    all_pass_rate: float
    original_all_pass_rate: float
    dynamic_all_pass_rate: float
    contamination_gap: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent": self.agent,
            "variants": self.variants,
            "public_pass_rate": self.public_pass_rate,
            "hidden_pass_rate": self.hidden_pass_rate,
            "metamorphic_pass_rate": self.metamorphic_pass_rate,
            "all_pass_rate": self.all_pass_rate,
            "original_all_pass_rate": self.original_all_pass_rate,
            "dynamic_all_pass_rate": self.dynamic_all_pass_rate,
            "contamination_gap": self.contamination_gap,
        }

