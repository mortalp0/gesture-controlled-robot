import unittest

import numpy as np

from baseline import compare, split
from verify import load_data, replay


class RobotTests(unittest.TestCase):
    def test_historical_replay(self):
        np.testing.assert_array_equal(replay(), [
            [139, 0, 0, 0, 0],
            [4, 86, 0, 22, 10],
            [0, 0, 104, 0, 34],
            [33, 0, 0, 52, 0],
            [87, 0, 0, 0, 3],
        ])

    def test_partitions(self):
        _, y = load_data()
        train, test = split(y)
        self.assertTrue(np.all(train ^ test))
        np.testing.assert_array_equal(np.bincount(y[test]), [28, 24, 28, 17, 18])

    def test_export(self):
        from export_model import HEADER, render
        self.assertEqual(HEADER.read_text(encoding="utf8"), render())

    def test_commands(self):
        for values in compare():
            self.assertEqual(values.shape, (115,))
            self.assertTrue(np.isin(values, np.arange(5)).all())
