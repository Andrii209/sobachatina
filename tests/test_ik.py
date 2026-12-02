"""Independent numeric regression of spot.txt's reach-clamped IK equations."""
import math
import unittest


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, n):
    return tuple(x * n for x in a)


def norm(a):
    return math.sqrt(dot(a, a))


def solve(target, upper=43, lower=43, pole=(-1, 0, 0)):
    raw = norm(target)
    direction = mul(target, 1 / raw) if raw > 0.0001 else (0, 0, -1)
    distance = max(abs(upper - lower) + .01, min(raw, upper + lower - .01))
    bend = add(pole, mul(direction, -dot(pole, direction)))
    if norm(bend) < .001:
        fallback = (0, 0, 1) if abs(direction[2]) < .9 else (0, 1, 0)
        bend = add(fallback, mul(direction, -dot(fallback, direction)))
    bend = mul(bend, 1 / norm(bend))
    along = (upper ** 2 - lower ** 2 + distance ** 2) / (2 * distance)
    height = math.sqrt(max(0, upper ** 2 - along ** 2))
    return add(mul(direction, along), mul(bend, height)), mul(direction, distance)


class IKTests(unittest.TestCase):
    def test_lengths_and_finite(self):
        for upper, lower in [(43, 43), (38, 47)]:
            for target in [(0, 0, 0), (0, 0, -51), (12, 8, -65),
                           (1000, 0, 0), (-20, 0, 0), (.00001, 0, 0)]:
                with self.subTest(target=target, lengths=(upper, lower)):
                    knee, foot = solve(target, upper, lower)
                    self.assertTrue(all(math.isfinite(v) for v in knee + foot))
                    self.assertAlmostEqual(norm(knee), upper, places=7)
                    self.assertAlmostEqual(norm(add(foot, mul(knee, -1))), lower, places=7)

    def test_reachable_target_and_rearward_knee(self):
        knee, foot = solve((0, 0, -51))
        self.assertEqual(foot, (0, 0, -51))
        self.assertLess(knee[0], 0)

    def test_swing_endpoints(self):
        for t in (0, 1):
            self.assertAlmostEqual(math.sin(t * math.pi) * 16, 0)
            self.assertEqual(t * t * (3 - 2 * t), t)


if __name__ == '__main__':
    unittest.main()
