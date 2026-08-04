"""Dynamic semantic transformations for seed programming tasks."""

from __future__ import annotations

from typing import Dict, List

from dyn_sem_bench.models import Problem, ProblemVariant
from dyn_sem_bench.tasks import ALLOCATE_REFERENCE, MERGE_REFERENCE, NORMALIZE_REFERENCE, seed_problems


RENAMES: Dict[str, List[str]] = {
    "normalize_scores": ["scale_grades", "normalize_latency_samples"],
    "merge_intervals": ["merge_time_windows", "combine_reserved_ranges"],
    "allocate_gpus": ["assign_accelerators", "grant_gpu_budget"],
}

PROMPT_CONTEXTS: Dict[str, List[str]] = {
    "normalize_scores": [
        "In a grading dashboard, map raw student scores to a zero-to-one scale while preserving relative order.",
        "In a latency profiler, scale observed latencies to the unit interval for visualization.",
    ],
    "merge_intervals": [
        "In a calendar engine, combine overlapping reserved time windows.",
        "In a memory allocator, combine overlapping address ranges after normalizing endpoints.",
    ],
    "allocate_gpus": [
        "In a cluster scheduler, grant accelerator requests in arrival order with a global budget.",
        "In an AI service, assign GPU slices while respecting remaining capacity and a per-request cap.",
    ],
}


def generate_variants(problems: List[Problem] = None) -> List[ProblemVariant]:
    problems = problems or seed_problems()
    variants: List[ProblemVariant] = []
    for problem in problems:
        variants.append(_make_variant(problem, problem.function_name, problem.prompt, "seed_surface", is_seed=True))
        for index, function_name in enumerate(RENAMES[problem.problem_id]):
            prompt = PROMPT_CONTEXTS[problem.problem_id][index]
            variants.append(_make_variant(problem, function_name, prompt, f"semantic_rename_{index}", is_seed=False))
        combined_prompt = (
            PROMPT_CONTEXTS[problem.problem_id][0]
            + " The implementation must also handle empty inputs, boundary cases, and malformed edge cases described by the tests."
        )
        variants.append(_make_variant(problem, problem.function_name + "_robust", combined_prompt, "constraint_rewrite", is_seed=False))
    return variants


def _make_variant(problem: Problem, function_name: str, prompt: str, transformation: str, is_seed: bool) -> ProblemVariant:
    return ProblemVariant(
        variant_id=f"{problem.problem_id}:{transformation}:{function_name}",
        source_problem_id=problem.problem_id,
        prompt=prompt,
        function_name=function_name,
        public_tests=problem.public_tests,
        hidden_tests=problem.hidden_tests,
        metamorphic_tests=problem.metamorphic_tests,
        reference_source=_reference_source(problem.problem_id, function_name),
        reference_function=problem.reference_function,
        transformation=transformation,
        is_seed_surface=is_seed,
        tags=problem.tags,
    )


def _reference_source(problem_id: str, function_name: str) -> str:
    if problem_id == "normalize_scores":
        return NORMALIZE_REFERENCE.format(name=function_name)
    if problem_id == "merge_intervals":
        return MERGE_REFERENCE.format(name=function_name)
    if problem_id == "allocate_gpus":
        return ALLOCATE_REFERENCE.format(name=function_name)
    raise ValueError(problem_id)

