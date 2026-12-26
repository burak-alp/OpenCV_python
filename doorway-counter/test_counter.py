import unittest
from counter import Counter


def play(path, **options):
    gate = Counter(**options)
    return [d for i, x in enumerate(path)
            for _, d in gate.step(i, {} if x is None else {"a": x})]


class CrossingTests(unittest.TestCase):
    def test_complete_trip(self):
        self.assertEqual(play([.2]*4 + [.8]*4 + [.2]*4), ["in", "out"])

    def test_hover(self):
        self.assertEqual(play([.2]*3 + [.49, .51]*30 + [.2]*3), [])

    def test_short_excursion(self):
        self.assertEqual(play([.2]*3 + [.75]*2 + [.2]*4), [])

    def test_unknown_origin(self):
        self.assertEqual(play([.5]*5 + [.9]*6), [])

    def test_new_target_after_occlusion(self):
        self.assertEqual(play([.2]*3 + [None]*5 + [.9]*5), [])

    def test_break_in_confirmation(self):
        self.assertEqual(play([.2]*3 + [.8, .8, None, .8, .8]), [])

    def test_tracks_move_in_opposite_directions(self):
        g = Counter(confirm=1)
        g.step(0, {1: .3, 2: .8})
        self.assertEqual(g.step(1, {1: .7, 2: .2}), [(1, "in"), (2, "out")])

    def test_validation(self):
        g = Counter()
        with self.assertRaises(ValueError):
            g.step(0, {"x": float("nan")})
        g.step(0, {})
        with self.assertRaises(ValueError):
            g.step(0, {})

    def test_skip_frames(self):
        g = Counter(confirm=1)
        g.step(0, {"x": .2})
        self.assertFalse(g.step(90, {"x": .8}))


if __name__ == "__main__":
    unittest.main()
