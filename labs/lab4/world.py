from abc import ABC, abstractmethod
from dataclasses import dataclass

from .hero import Hero
from .items import Dice, Rune, Focus, Catalog
from .combat import Balanced, Round, fight
from typing import Protocol


class Shadow:
    name = 'Лесная тень'
    health = 50
    strength = 10

    def attack(self, turn: int):
        return self.strength + Dice().roll(-3, 3)


class Phantom(Shadow):
    name = 'Призрак прилива'
    health = 95
    strength = 14

    def attack(self, turn: int):
        return super().attack(turn) + (6 if turn % 3 == 0 else 0)


class Dragon(Shadow):
    name = 'Дракон затмения'
    health = 185
    strength = 22

    def attack(self, turn: int):
        return super().attack(turn) + (10 if turn % 2 == 0 else 0)


class Enemy(Protocol):
    name: str
    health: int

    def attack(self, turn: int) -> int:
        ...


class HauntedFocus:
    """Адаптер переводит характеристики предмета в интерфейс врага."""
    def __init__(self, focus: Focus):
        self.focus = focus
        self.name = 'Одержимый артефакт — ' + focus.name
        self.health = 6 * focus.power

    def attack(self, turn):
        return self.focus.power + (4 if turn % 2 == 0 else 0)


class EnemyDecorator:
    def __init__(self, inner: Enemy):
        self.inner = inner
        self.health = inner.health
        self.name = inner.name

    def attack(self, turn):
        return self.inner.attack(turn)


class Armored(EnemyDecorator):
    def __init__(self, inner):
        super().__init__(inner)
        self.health += 20
        self.name += ' [панцирь]'


class Legendary(EnemyDecorator):
    def __init__(self, inner):
        super().__init__(inner)
        self.name += ' [легендарный]'

    def attack(self, turn):
        return self.inner.attack(turn) + 3


class Windfury(EnemyDecorator):
    def __init__(self, inner):
        super().__init__(inner)
        self.name += ' [буря]'

    def attack(self, turn):
        return self.inner.attack(turn) * (2 if turn % 3 == 0 else 1)


@dataclass
class Report:
    victory: bool
    rounds: list[Round]
    enemy: str
    result: list[str]
    place: str
    tactic: str
    seed: int
    final: bool
    rare: bool

    @property
    def lines(self) -> list[str]:
        from .console_view import report_lines
        return report_lines(self)


class Location(ABC):
    final = False

    def __init__(self, catalog=None):
        self.catalog = catalog or Catalog()

    @abstractmethod
    def create_enemy(self) -> Enemy:
        ...

    def explore(self, hero: Hero, seed: int, tactic=Balanced()) -> Report:
        dice = Dice()
        dice.reseed(seed)
        enemy = self.create_enemy()
        if dice.roll(1, 5) == 1:
            enemy = Armored(enemy)
        if dice.roll(1, 5) == 1:
            enemy = Windfury(enemy)
        if dice.roll(1, 5) == 1:
            enemy = Legendary(enemy)
        victory, rounds = fight(hero, enemy, tactic)
        lines = []
        rare = False
        if victory:
            gold = dice.roll(15, 25) * self.rank
            rare = dice.roll(1, 4) == 1
            rune = Rune('Звезда' if rare else 'Свет маяка', self.rank + 1 + int(rare))
            hero.reward(50 * self.rank, gold, rune)
            lines.append(f'Победа! +{50*self.rank} опыта, +{gold} монет, {rune.name} +{rune.bonus}')
            if dice.roll(1, 2) == 1:
                loot = self.catalog.create(self.loot_key)
                if rare:
                    loot.runes.append(Rune('Прилив', self.rank))
                hero.inventory.append(loot)
                lines.append(f'Добыча: {loot}')
        else:
            lost = min(10, hero.gold)
            hero.gold -= lost
            lines.append(f'Поражение. Потеряно монет: {lost}.')
        return Report(victory, rounds, f'{enemy.name} ({enemy.health} ОЗ)', lines,
                      self.title, tactic.title, seed, self.final, rare)


class Manor(Location):
    loot_key = 'moon'
    title = 'Проклятый особняк'
    rank = 2

    def create_enemy(self):
        return HauntedFocus(self.catalog.create_as(('wind', 'moon', 'sun')[Dice().roll(0, 2)], Focus))


class Forest(Location):
    loot_key = 'shell'
    title = 'Сумеречный лес'
    rank = 1

    def create_enemy(self):
        return Shadow()


class Bay(Location):
    loot_key = 'tide'
    title = 'Затонувшая бухта'
    rank = 2

    def create_enemy(self):
        return Phantom()


class Lighthouse(Location):
    loot_key = 'beacon'
    final = True
    title = 'Погасший маяк'
    rank = 3

    def create_enemy(self):
        return Dragon()


def create_locations(catalog):
    return Forest(catalog), Bay(catalog), Manor(catalog), Lighthouse(catalog)


LOCATIONS = create_locations(Catalog())
