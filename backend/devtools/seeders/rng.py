"""Seeded random source isolated from Python's global random state."""

import random


class Rng:
    def __init__(self, seed: int, *, disabled_generators=()) -> None:
        self._rng = random.Random(seed)
        self.seed = seed
        self.disabled_generators = frozenset(disabled_generators)

    def pick(self, seq):
        return self._rng.choice(seq)

    def sample(self, seq, k: int):
        return self._rng.sample(list(seq), k)

    def shuffle(self, seq) -> None:
        self._rng.shuffle(seq)

    def randint(self, low: int, high: int) -> int:
        return self._rng.randint(low, high)

    def uniform(self, low: float, high: float) -> float:
        return self._rng.uniform(low, high)

    def random(self) -> float:
        return self._rng.random()
