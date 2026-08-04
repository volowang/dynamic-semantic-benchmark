#!/usr/bin/env python3
"""Run the dynamic semantic benchmark."""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dyn_sem_bench.benchmark import run_benchmark


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/dynamic_semantic_results.json")
    args = parser.parse_args()

    result = run_benchmark()
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)

    print(f"semantic preservation: {result['benchmark']['semantic_preservation_rate']:.3f}")
    print(f"{'agent':24} {'public':>7} {'hidden':>7} {'meta':>7} {'all':>7} {'orig':>7} {'dyn':>7} {'gap':>7}")
    for row in result["summary"]:
        print(
            f"{row['agent']:24} {row['public_pass_rate']:7.3f} {row['hidden_pass_rate']:7.3f} "
            f"{row['metamorphic_pass_rate']:7.3f} {row['all_pass_rate']:7.3f} "
            f"{row['original_all_pass_rate']:7.3f} {row['dynamic_all_pass_rate']:7.3f} "
            f"{row['contamination_gap']:7.3f}"
        )
    print(f"\nwrote {args.output}")


if __name__ == "__main__":
    main()

