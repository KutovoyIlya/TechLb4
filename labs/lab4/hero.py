from dataclasses import dataclass, field

from .items import Focus, Ward, KitFactory, Rune, Item


@dataclass
class Hero:
    name: str
    role: str
    focus: Focus
    ward: Ward
    level: int = 1
    xp: int = 0
    gold: int = 20
    bag: list[Rune] = field(default_factory=list)
    achievements: list[str] = field(default_factory=list)

    inventory: list[Item] = field(default_factory=list)

    def attack(self, turn: int) -> int:
        return self.focus.damage() + 2 * self.level

    def equip(self, index: int) -> None:
        item = self.inventory[index]
        if isinstance(item, Focus):
            self.inventory[index], self.focus = self.focus, item
        elif isinstance(item, Ward):
            self.inventory[index], self.ward = self.ward, item
        else:
            raise ValueError('Этот предмет нельзя экипировать')

    @property
    def health(self):
        return 80 + 10 * self.level

    def reward(self, xp: int, gold: int, rune: Rune):
        self.xp += xp
        self.gold += gold
        self.bag.append(rune)
        while self.xp >= 100:
            self.xp -= 100
            self.level += 1

    def apply_rune(self, index: int, target: Focus | Ward):
        if target is not self.focus and target is not self.ward:
            raise ValueError('Выберите снаряжение героя')
        target.runes.append(self.bag.pop(index))

    def train(self):
        if self.gold < 40:
            raise ValueError('Нужно 40 монет')
        self.gold -= 40
        self.level += 1

    def __str__(self):
        return (f'{self.name} · {self.role} · уровень {self.level} · '
                f'здоровье {self.health} · опыт {self.xp}/100 · золото {self.gold}\n'
                f'Сила: {self.focus} | Защита: {self.ward}')


class HeroBuilder:
    def __init__(self):
        self._name = ''
        self._kit = None
        self._level = 1

    def named(self, name: str):
        self._name = name.strip()
        return self

    def with_kit(self, kit: KitFactory):
        self._kit = kit
        return self

    def at_level(self, level: int):
        self._level = level
        return self

    def build(self) -> Hero:
        if not self._name:
            raise ValueError('Введите имя героя')
        if self._kit is None:
            raise ValueError('Выберите класс героя')
        if self._level < 1:
            raise ValueError('Минимальный уровень — 1')
        return Hero(self._name, self._kit.title, self._kit.create_focus(),
                    self._kit.create_ward(), self._level)
