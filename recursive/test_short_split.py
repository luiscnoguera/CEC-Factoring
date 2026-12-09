import unittest
from recursive.short_split import split


class ShortSplitTests(unittest.TestCase):
    def test_verified_and_no_signal(self):
        for N in (77, 1067, 105, 81):
            d,_ = split(N)
            self.assertTrue(d and 1<d<N and N%d==0)
        d,_ = split(101,batch=lambda *args:(1,[0,0,0]))
        self.assertIsNone(d)
