import unittest
from code.webapp import algorithms as alg


class TestStringAlgorithms(unittest.TestCase):

    def test_bruteforce_simple(self):
        text = "ababcabcabababd"
        pattern = "ababd"
        matches, comps = alg.brute_force_search(text, pattern)
        self.assertEqual(matches, [10])
        self.assertGreaterEqual(comps, 0)

    def test_kmp_simple(self):
        text = "ababcabcabababd"
        pattern = "ababd"
        matches, comps = alg.kmp_search(text, pattern)
        self.assertEqual(matches, [10])
        self.assertGreaterEqual(comps, 0)

    def test_rk_simple(self):
        text = "ababcabcabababd"
        pattern = "ababd"
        matches, comps = alg.rabin_karp_search(text, pattern)
        self.assertEqual(matches, [10])
        self.assertGreaterEqual(comps, 0)

    def test_multiple_occurrences(self):
        text = "aaaabaaaab"
        pattern = "aaab"
        # occurrences at indices 1 and 6
        bf_matches, _ = alg.brute_force_search(text, pattern)
        kmp_matches, _ = alg.kmp_search(text, pattern)
        rk_matches, _ = alg.rabin_karp_search(text, pattern)
        self.assertEqual(bf_matches, [1, 6])
        self.assertEqual(kmp_matches, [1, 6])
        self.assertEqual(rk_matches, [1, 6])

    def test_empty_pattern(self):
        text = "hello"
        pattern = ""
        bf_matches, _ = alg.brute_force_search(text, pattern)
        kmp_matches, _ = alg.kmp_search(text, pattern)
        rk_matches, _ = alg.rabin_karp_search(text, pattern)
        self.assertEqual(bf_matches, list(range(len(text) + 1)))
        self.assertEqual(kmp_matches, list(range(len(text) + 1)))
        self.assertEqual(rk_matches, list(range(len(text) + 1)))

    def test_pattern_longer_than_text(self):
        text = "short"
        pattern = "thispatternistoolong"
        bf_matches, _ = alg.brute_force_search(text, pattern)
        kmp_matches, _ = alg.kmp_search(text, pattern)
        rk_matches, _ = alg.rabin_karp_search(text, pattern)
        self.assertEqual(bf_matches, [])
        self.assertEqual(kmp_matches, [])
        self.assertEqual(rk_matches, [])

    def test_search_multiple_case_insensitive(self):
        text = "Python developer with experience in Machine Learning and SQL"
        patterns = ["python", "machine learning", "sql", "java"]
        results = alg.search_multiple(text, patterns, algorithm='kmp', case_sensitive=False)
        self.assertEqual(results['python']['count'], 1)
        self.assertEqual(results['machine learning']['count'], 1)
        self.assertEqual(results['sql']['count'], 1)
        self.assertEqual(results['java']['count'], 0)


if __name__ == '__main__':
    unittest.main()
