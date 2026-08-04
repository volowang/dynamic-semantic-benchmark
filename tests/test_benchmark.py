import unittest

from dyn_sem_bench.benchmark import run_benchmark


class BenchmarkTests(unittest.TestCase):
    def test_benchmark_detects_contamination_gap(self):
        result = run_benchmark()
        self.assertEqual(result["benchmark"]["semantic_preservation_rate"], 1.0)
        rows = {row["agent"]: row for row in result["summary"]}
        self.assertGreater(rows["contaminated_memorizer"]["contamination_gap"], 0.5)
        self.assertEqual(rows["semantic_agent"]["all_pass_rate"], 1.0)
        self.assertLess(rows["public_test_optimizer"]["hidden_pass_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()

