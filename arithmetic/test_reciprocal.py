from math import gcd
import unittest
from arithmetic.reciprocal import controlled


class ReciprocalTests(unittest.TestCase):
    def test_full_permutations(self):
        for modulus in range(2, 66):
            for c in range(1, modulus):
                if gcd(c, modulus) != 1:
                    continue
                inverse = pow(c, -1, modulus)
                for x in range(1 << modulus.bit_length()):
                    for control in range(2):
                        y = controlled(control, x, c, modulus)
                        expected = c*x % modulus if control and x < modulus else x
                        self.assertEqual(y, expected)
                        self.assertEqual(controlled(control, y, inverse, modulus), x)

    def test_nonunit_rejected(self):
        with self.assertRaises(ValueError):
            controlled(1, 3, 5, 15)
