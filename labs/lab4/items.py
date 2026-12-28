from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from typing import TypeVar

from .dice import Dice


@dataclass(frozen=True)
class Rune:
    name: str
    bonus: int


@dataclass
class Item:
    name: str
    base: int
    runes: list[Rune] = field(default_factory=list)

    @property
    def price(self) -> int:
        return self.power * 5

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


    def damage(self) -> int:
        return self.power + Dice().roll(0, 4)


class WindCrystal(Focus):
    def damage(self) -> int:
        return self.power * (2 if Dice().roll(1, 5) == 1 else 1)


class MoonSphere(Focus):
    def damage(self) -> int:
        return self.power + Dice().roll(-2, 6)


class Ward(Item):
    """Защита героя."""


Equipment = TypeVar('Equipment', bound=Item)


class Catalog:
    def __init__(self):
        self._templates = {
            'sun': Focus('Солнечный камень', 10),
            'wind': WindCrystal('Кристалл ветра', 12),
            'moon': MoonSphere('Лунная сфера', 14),
            'oak': Ward('Дубовая печать', 5),
            'mist': Ward('Плащ тумана', 3),
            'silk': Ward('Шёлковая мантия', 1),
            'tide': Focus('Сердце прилива', 18),
            'shell': Ward('Панцирь краба', 8),
            'beacon': Focus('Пламя маяка', 24),
        }

    def create(self, key: str) -> Item:
        if key not in self._templates:
            raise ValueError(f'Неизвестный предмет: {key}')
        return self._templates[key].clone()

    def create_as(self, key: str, kind: type[Equipment]) -> Equipment:
        item = self.create(key)
        if not isinstance(item, kind):
            raise ValueError(f'Неверный тип предмета: {key}')
        return item


class KitFactory(ABC):
    """Абстрактная фабрика создаёт два предмета одного класса героя."""
    title: str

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

    def create_focus(self) -> Focus:
        return self.catalog.create_as('sun', Focus)

    def create_ward(self) -> Ward:
        return self.catalog.create_as('oak', Ward)


class ScoutKit(KitFactory):
    title = 'Следопыт'

    def create_focus(self) -> Focus:
        return self.catalog.create_as('wind', Focus)

    def create_ward(self) -> Ward:
        return self.catalog.create_as('mist', Ward)


class MageKit(KitFactory):
    title = 'Маг'

    def create_focus(self) -> Focus:
        return self.catalog.create_as('moon', Focus)

    def create_ward(self) -> Ward:
        return self.catalog.create_as('silk', Ward)


KITS = (GuardianKit, ScoutKit, MageKit)
