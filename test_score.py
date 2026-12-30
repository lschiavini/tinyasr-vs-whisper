import unittest
from score import compare, differences, words


class Scoring(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(words("I’m here—today!"), words("I am here today"))

    def test_all_edits(self):
        _, stats = compare("a b c d e f".split(), "z a b x d f".split())
        self.assertEqual(stats, [1, 1, 1, 3, "50.00%"])

    def test_adjacent_edits_and_extra_words(self):
        ref = "one two three".split()
        cases = ["one new two three", "one three", "one two three more"]
        models = {s: compare(ref, s.split())[0] for s in cases}
        rows = list(differences(ref, models))
        self.assertEqual(rows[0][2:6], ["two", "new two", "—", "two"])
        self.assertEqual(rows[1][2:6], ["—", "—", "—", "more"])
