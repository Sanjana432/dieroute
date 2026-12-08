import unittest

from scenario import FIXTURES, WIDTH, inspect, route, run


class RouterTests(unittest.TestCase):
    def test_repeated_net_exposes_overflow_wire_length_tradeoff(self):
        report = run({"scenario":"trunk","capacity":"2","penalty":"12"})
        metrics = dict(report["metrics"])
        self.assertEqual(metrics["Baseline overflow"], 35)
        self.assertLess(metrics["Weighted overflow"], 35)
        self.assertGreater(metrics["Weighted wire steps"], metrics["Baseline wire steps"])

    def test_paths_are_adjacent_simple_and_accounted_for(self):
        for name, nets in FIXTURES.items():
            paths = route(nets, 2, 16)
            loads, _ = inspect(paths, 2)
            with self.subTest(name=name):
                self.assertEqual(sum(loads.values()), sum(len(path)-1 for path in paths))
                for path, (first, last) in zip(paths, nets, strict=True):
                    self.assertEqual((path[0], path[-1]), (first, last))
                    self.assertEqual(len(set(path)), len(path))
                    for a, b in zip(path, path[1:]):
                        self.assertEqual(abs(a % WIDTH - b % WIDTH) + abs(a // WIDTH - b // WIDTH), 1)

    def test_input_bounds(self):
        with self.assertRaises(ValueError):
            run({"scenario":"cross","capacity":"0","penalty":"1"})
