from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from random import Random


class Dice:
    """Одиночка для однопоточной консольной игры."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.random = Random()
        return cls._instance

    def roll(self, low: int, high: int) -> int:
        return self.random.randint(low, high)

    def reseed(self, seed: int):
        self.random.seed(seed)


@dataclass(frozen=True)
class Rune:
    name: str
    bonus: int


@dataclass
class Item:
    name: str
    base: int
    runes: list[Rune] = field(default_factory=list)

    def clone(self):
        # Прототип. Список независим, неизменяемые руны можно разделять.
        return replace(self, runes=self.runes.copy())

    @property
    def power(self):
        return self.base + sum(r.bonus for r in self.runes)

    def __str__(self):
        marks = ''.join(f' [{r.name}]' for r in self.runes)
        return f'{self.name}{marks} (+{self.power})'


class Focus(Item):
    """Источник силы героя."""


class Ward(Item):
    """Защита героя."""


class Catalog:
    def __init__(self):
        self._templates = {
            'sun': Focus('Солнечный камень', 10),
            'wind': Focus('Кристалл ветра', 12),
            'moon': Focus('Лунная сфера', 14),
            'oak': Ward('Дубовая печать', 5),
            'mist': Ward('Плащ тумана', 3),
            'silk': Ward('Шёлковая мантия', 1),
        }

    def create(self, key: str) -> Item:
        return self._templates[key].clone()


class KitFactory(ABC):
    """Абстрактная фабрика создаёт два предмета одного класса героя."""
    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    @abstractmethod
    def create_focus(self) -> Focus:
        ...

    @abstractmethod
    def create_ward(self) -> Ward:
        ...


class GuardianKit(KitFactory):
    title = 'Хранитель'

    def create_focus(self):
        return self.catalog.create('sun')

    def create_ward(self):
        return self.catalog.create('oak')


class ScoutKit(KitFactory):
    title = 'Следопыт'

    def create_focus(self):
        return self.catalog.create('wind')

    def create_ward(self):
        return self.catalog.create('mist')


class MageKit(KitFactory):
    title = 'Маг'

    def create_focus(self):
        return self.catalog.create('moon')

    def create_ward(self):
        return self.catalog.create('silk')


KITS = (GuardianKit, ScoutKit, MageKit)
