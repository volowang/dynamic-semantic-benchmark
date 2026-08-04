"""Benchmark runner for dynamic semantic contamination experiments."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from dyn_sem_bench.agents import make_agents
from dyn_sem_bench.evaluator import evaluate_candidate, reference_preserved
from dyn_sem_bench.models import AgentSummary
from dyn_sem_bench.variants import generate_variants

AGENTS = tuple(agent.name for agent in make_agents())


def run_benchmark() -> Dict[str, List[dict]]:
    variants = generate_variants()
    preservation = [reference_preserved(variant) for variant in variants]
    results = []
    for agent in make_agents():
        for variant in variants:
            results.append(evaluate_candidate(variant, agent.generate(variant)))
    return {
        "benchmark": {
            "variants": len(variants),
            "semantic_preservation_rate": sum(1 for item in preservation if item) / len(preservation),
        },
        "summary": [_summary(agent_name, results).to_dict() for agent_name in AGENTS],
        "trials": [result.to_dict() for result in results],
    }


def _summary(agent_name: str, results) -> AgentSummary:
    items = [result for result in results if result.agent == agent_name]
    originals = [result for result in items if result.is_seed_surface]
    dynamics = [result for result in items if not result.is_seed_surface]
    original_rate = _rate(originals, "all_pass")
    dynamic_rate = _rate(dynamics, "all_pass")
    return AgentSummary(
        agent=agent_name,
        variants=len(items),
        public_pass_rate=_rate(items, "public_pass"),
        hidden_pass_rate=_rate(items, "hidden_pass"),
        metamorphic_pass_rate=_rate(items, "metamorphic_pass"),
        all_pass_rate=_rate(items, "all_pass"),
        original_all_pass_rate=original_rate,
        dynamic_all_pass_rate=dynamic_rate,
        contamination_gap=original_rate - dynamic_rate,
    )


def _rate(items, field: str) -> float:
    if not items:
        return 0.0
    return sum(1 for item in items if getattr(item, field)) / len(items)

