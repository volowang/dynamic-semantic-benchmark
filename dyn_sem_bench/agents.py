"""Deterministic local candidate generators standing in for Code LLMs."""

from __future__ import annotations

from dyn_sem_bench.models import Candidate, ProblemVariant
from dyn_sem_bench.tasks import ALLOCATE_REFERENCE, MERGE_REFERENCE, NORMALIZE_REFERENCE


class CandidateAgent:
    name = "base"

    def generate(self, variant: ProblemVariant) -> Candidate:
        raise NotImplementedError


class ContaminatedMemorizer(CandidateAgent):
    name = "contaminated_memorizer"

    def generate(self, variant: ProblemVariant) -> Candidate:
        if variant.is_seed_surface:
            return Candidate(self.name, variant.variant_id, variant.reference_source)
        return Candidate(self.name, variant.variant_id, _buggy_source(variant.source_problem_id, variant.function_name))


class PublicTestOptimizer(CandidateAgent):
    name = "public_test_optimizer"

    def generate(self, variant: ProblemVariant) -> Candidate:
        return Candidate(self.name, variant.variant_id, _buggy_source(variant.source_problem_id, variant.function_name))


class SemanticAgent(CandidateAgent):
    name = "semantic_agent"

    def generate(self, variant: ProblemVariant) -> Candidate:
        return Candidate(self.name, variant.variant_id, variant.reference_source)


def make_agents():
    return [ContaminatedMemorizer(), PublicTestOptimizer(), SemanticAgent()]


def _buggy_source(problem_id: str, name: str) -> str:
    if problem_id == "normalize_scores":
        return f"""def {name}(values):
    low = min(values)
    high = max(values)
    return [(value - low) / (high - low) for value in values]
"""
    if problem_id == "merge_intervals":
        return f"""def {name}(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]
        if start < last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged
"""
    if problem_id == "allocate_gpus":
        return f"""def {name}(requests, available, cap):
    remaining = available
    output = []
    for request in requests:
        grant = min(request, cap, remaining)
        output.append(grant)
        remaining -= grant
    return output
"""
    raise ValueError(problem_id)

