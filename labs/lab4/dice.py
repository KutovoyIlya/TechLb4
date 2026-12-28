from random import Random


class Dice:
    """Одиночка для однопоточной консольной игры."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._random = Random()
        return cls._instance

    def roll(self, low: int, high: int) -> int:
        return self._random.randint(low, high)

    def reseed(self, seed: int) -> None:
        self._random.seed(seed)

    def next_seed(self) -> int:
        return self.roll(0, 999_999)
