import unittest

from dyn_sem_bench.evaluator import reference_preserved
from dyn_sem_bench.tasks import seed_problems
from dyn_sem_bench.variants import generate_variants


class VariantTests(unittest.TestCase):
    def test_variants_are_generated_for_each_seed(self):
        seeds = seed_problems()
        variants = generate_variants(seeds)
        self.assertEqual(len(variants), len(seeds) * 4)
        self.assertTrue(any(not variant.is_seed_surface for variant in variants))

    def test_reference_preserves_all_variant_semantics(self):
        for variant in generate_variants():
            self.assertTrue(reference_preserved(variant), variant.variant_id)


if __name__ == "__main__":
    unittest.main()

