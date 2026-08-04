# Dynamic Semantic Benchmark for Code LLMs Under Contamination

This repository is a compact research prototype for contamination-resistant Code LLM evaluation.

It is motivated by Prof. Simin Chen's work on LLMs for Code and Software Engineering, especially dynamic benchmarking under data contamination, automated programming-problem generation, and code semantic reasoning.

## Research Question

Can dynamically generated semantic variants expose the gap between memorizing public benchmark tasks and genuinely solving the underlying programming problem?

## Method

The benchmark starts from seed programming tasks and generates semantic variants through:

- function renaming,
- context/story rewriting,
- constraint rewriting,
- hidden edge-case checks,
- metamorphic tests.

Each generated variant is validated by a reference implementation before it is used for evaluation. This separates two questions:

- Did the benchmark generator preserve the intended semantics?
- Did the candidate solver generalize beyond the original contaminated surface form?

## Candidate Agents

The project uses deterministic local candidate generators instead of external LLM APIs:

- `contaminated_memorizer`: solves the original seed surface but falls back to shallow solutions on dynamic variants.
- `public_test_optimizer`: writes solutions that pass public tests but miss hidden semantic requirements.
- `semantic_agent`: stands in for a robust model that solves the underlying task semantics.

## Metrics

- semantic preservation rate of generated variants,
- public-test pass rate,
- hidden-test pass rate,
- metamorphic-test pass rate,
- all-check pass rate,
- original-vs-dynamic contamination gap.

## Run

```bash
python3 -m unittest discover -s tests
python3 scripts/run_benchmark.py --output outputs/dynamic_semantic_results.json
```

Expected pattern:

```text
semantic preservation: 1.000
agent                      public  hidden    meta     all    orig     dyn     gap
contaminated_memorizer      1.000   0.250   1.000   0.250   1.000   0.000   1.000
public_test_optimizer       1.000   0.000   1.000   0.000   0.000   0.000   0.000
semantic_agent              1.000   1.000   1.000   1.000   1.000   1.000   0.000
```

## Project Layout

```text
dyn_sem_bench/
  tasks.py       # seed tasks and reference semantics
  variants.py    # dynamic semantic variant generation
  agents.py      # deterministic candidate generators
  evaluator.py   # public, hidden, and metamorphic evaluation
  benchmark.py   # aggregate benchmark metrics
scripts/
  run_benchmark.py
tests/
  test_variants.py
  test_benchmark.py
```

## Natural Extensions

- Replace local candidate generators with real Code LLM APIs.
- Add AST-level problem transformations and semantic equivalence checking.
- Add contamination probes for HumanEval, MBPP, and CodeContests-style tasks.
- Measure difficulty stability and diversity with model-agnostic features.
- Add explanation-guided repair from the companion project.
