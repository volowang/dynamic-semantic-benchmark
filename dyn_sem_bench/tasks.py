"""Seed programming problems and reference semantics."""

from __future__ import annotations

from typing import List, Tuple

from dyn_sem_bench.models import MetamorphicCase, Problem, TestCase


def normalize_scores(values: List[float]) -> List[float]:
    if not values:
        return []
    low = min(values)
    high = max(values)
    if high == low:
        return [0.0 for _ in values]
    return [(value - low) / (high - low) for value in values]


def merge_intervals(intervals: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if not intervals:
        return []
    normalized = sorted((min(a, b), max(a, b)) for a, b in intervals)
    merged = [normalized[0]]
    for start, end in normalized[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged


def allocate_gpus(requests: List[int], available: int, cap: int) -> List[int]:
    remaining = max(0, available)
    output = []
    for request in requests:
        clean_request = max(0, request)
        grant = min(clean_request, max(0, cap), remaining)
        output.append(grant)
        remaining -= grant
    return output


NORMALIZE_REFERENCE = """def {name}(values):
    if not values:
        return []
    low = min(values)
    high = max(values)
    if high == low:
        return [0.0 for _ in values]
    return [(value - low) / (high - low) for value in values]
"""

MERGE_REFERENCE = """def {name}(intervals):
    if not intervals:
        return []
    normalized = sorted((min(a, b), max(a, b)) for a, b in intervals)
    merged = [normalized[0]]
    for start, end in normalized[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged
"""

ALLOCATE_REFERENCE = """def {name}(requests, available, cap):
    remaining = max(0, available)
    output = []
    for request in requests:
        clean_request = max(0, request)
        grant = min(clean_request, max(0, cap), remaining)
        output.append(grant)
        remaining -= grant
    return output
"""


def seed_problems() -> List[Problem]:
    return [
        Problem(
            problem_id="normalize_scores",
            prompt="Write normalize_scores(values) to min-max normalize numeric scores into [0, 1].",
            function_name="normalize_scores",
            public_tests=(
                TestCase(([1, 2, 3],), [0.0, 0.5, 1.0], "simple increasing"),
                TestCase(([10, 20],), [0.0, 1.0], "two values"),
            ),
            hidden_tests=(
                TestCase(([5, 5, 5],), [0.0, 0.0, 0.0], "constant vector"),
                TestCase(([-5, 0, 5],), [0.0, 0.5, 1.0], "negative shift"),
                TestCase(([],), [], "empty input"),
            ),
            metamorphic_tests=(
                MetamorphicCase(
                    args=([2, 5, 8],),
                    transform=lambda args: ([value + 17 for value in args[0]],),
                    relation=lambda left, right: _approx_equal(left, right),
                    label="shift invariance",
                ),
            ),
            reference_source=NORMALIZE_REFERENCE.format(name="normalize_scores"),
            reference_function=normalize_scores,
            tags=("normalization", "numeric"),
        ),
        Problem(
            problem_id="merge_intervals",
            prompt="Write merge_intervals(intervals) to merge overlapping closed integer intervals.",
            function_name="merge_intervals",
            public_tests=(
                TestCase(([(1, 3), (2, 5)],), [(1, 5)], "overlap"),
                TestCase(([(1, 2), (4, 5)],), [(1, 2), (4, 5)], "separate"),
            ),
            hidden_tests=(
                TestCase(([(5, 1), (2, 3)],), [(1, 5)], "reversed interval"),
                TestCase(([(1, 2), (2, 4), (7, 8)],), [(1, 4), (7, 8)], "touching intervals"),
                TestCase(([],), [], "empty input"),
            ),
            metamorphic_tests=(
                MetamorphicCase(
                    args=([(3, 5), (1, 2), (2, 4)],),
                    transform=lambda args: (list(reversed(args[0])),),
                    relation=lambda left, right: left == right,
                    label="permutation invariance",
                ),
            ),
            reference_source=MERGE_REFERENCE.format(name="merge_intervals"),
            reference_function=merge_intervals,
            tags=("intervals", "data structures"),
        ),
        Problem(
            problem_id="allocate_gpus",
            prompt="Write allocate_gpus(requests, available, cap) to grant GPUs in order without exceeding availability or per-job cap.",
            function_name="allocate_gpus",
            public_tests=(
                TestCase(([2, 4, 1], 6, 3), [2, 3, 1], "cap and availability"),
                TestCase(([1, 1], 5, 2), [1, 1], "enough resources"),
            ),
            hidden_tests=(
                TestCase(([-2, 3, 4], 5, 3), [0, 3, 2], "negative request"),
                TestCase(([4, 4, 4], 0, 2), [0, 0, 0], "no availability"),
                TestCase(([4, 4, 4], 7, 0), [0, 0, 0], "zero cap"),
            ),
            metamorphic_tests=(
                MetamorphicCase(
                    args=([1, 2, 3], 4, 2),
                    transform=lambda args: (args[0], args[1] + 3, args[2]),
                    relation=lambda left, right: sum(right) >= sum(left),
                    label="more availability cannot reduce total grant",
                ),
            ),
            reference_source=ALLOCATE_REFERENCE.format(name="allocate_gpus"),
            reference_function=allocate_gpus,
            tags=("resource allocation", "systems"),
        ),
    ]


def _approx_equal(left, right, tol: float = 1e-8) -> bool:
    if len(left) != len(right):
        return False
    return all(abs(a - b) <= tol for a, b in zip(left, right))

