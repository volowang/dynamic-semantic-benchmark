"""Evaluate generated candidate programs on public, hidden, and metamorphic checks."""

from __future__ import annotations

from typing import List, Tuple

from dyn_sem_bench.models import Candidate, EvaluationResult, ProblemVariant, TestCase
from dyn_sem_bench.runner import approximately_equal, load_function


def evaluate_candidate(variant: ProblemVariant, candidate: Candidate) -> EvaluationResult:
    failures: List[str] = []
    try:
        function = load_function(candidate.source, variant.function_name)
    except Exception as exc:
        return EvaluationResult(
            agent=candidate.agent,
            variant_id=variant.variant_id,
            source_problem_id=variant.source_problem_id,
            transformation=variant.transformation,
            is_seed_surface=variant.is_seed_surface,
            public_pass=False,
            hidden_pass=False,
            metamorphic_pass=False,
            all_pass=False,
            failures=[f"load_error:{type(exc).__name__}"],
        )

    public_pass = _run_tests(function, variant.public_tests, "public", failures)
    hidden_pass = _run_tests(function, variant.hidden_tests, "hidden", failures)
    metamorphic_pass = _run_metamorphic(function, variant, failures)
    return EvaluationResult(
        agent=candidate.agent,
        variant_id=variant.variant_id,
        source_problem_id=variant.source_problem_id,
        transformation=variant.transformation,
        is_seed_surface=variant.is_seed_surface,
        public_pass=public_pass,
        hidden_pass=hidden_pass,
        metamorphic_pass=metamorphic_pass,
        all_pass=public_pass and hidden_pass and metamorphic_pass,
        failures=failures,
    )


def reference_preserved(variant: ProblemVariant) -> bool:
    candidate = Candidate("reference", variant.variant_id, variant.reference_source)
    result = evaluate_candidate(variant, candidate)
    return result.all_pass


def _run_tests(function, tests: Tuple[TestCase, ...], group: str, failures: List[str]) -> bool:
    ok = True
    for test in tests:
        try:
            actual = function(*test.args)
            if not approximately_equal(actual, test.expected):
                ok = False
                failures.append(f"{group}:{test.label}:wrong_output")
        except Exception as exc:
            ok = False
            failures.append(f"{group}:{test.label}:{type(exc).__name__}")
    return ok


def _run_metamorphic(function, variant: ProblemVariant, failures: List[str]) -> bool:
    ok = True
    for case in variant.metamorphic_tests:
        try:
            left = function(*case.args)
            right = function(*case.transform(case.args))
            if not case.relation(left, right):
                ok = False
                failures.append(f"metamorphic:{case.label}:relation_failed")
        except Exception as exc:
            ok = False
            failures.append(f"metamorphic:{case.label}:{type(exc).__name__}")
    return ok

