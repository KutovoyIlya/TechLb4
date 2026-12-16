from abc import ABC, abstractmethod
from dataclasses import dataclass

from .hero import Hero
from .items import Dice, Rune, Focus, Catalog
from .combat import Balanced, Damage, defense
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


class Windfury(EnemyDecorator):
    def __init__(self, inner):
        super().__init__(inner)
        self.name += ' [буря]'

    def attack(self, turn):
        return self.inner.attack(turn) * (2 if turn % 3 == 0 else 1)


@dataclass
class Report:
    victory: bool
    lines: list[str]
    place: str
    tactic: str
    seed: int
    final: bool
    rare: bool


class Location(ABC):
    final = False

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
        hp, remaining = hero.health, enemy.health
        protection = defense(hero)
        lines = [f'{self.title} · сид {seed} · {tactic.title} · {enemy.name} ({remaining} ОЗ)']
        turn = 0
        while hp and remaining:
            turn += 1
            action, outgoing, incoming = tactic.choose(hp, hero.health).value
            hit = int((hero.focus.power + 2 * hero.level + dice.roll(0, 4)) * outgoing)
            remaining = max(0, remaining - hit)
            notes = []
            if remaining:
                damage = Damage(int(enemy.attack(turn) * incoming), notes)
                protection.handle(damage)
                hp = max(0, hp - damage.amount)
            lines.append(f'{turn}. {action} | {hero.name}: {hp} | враг: {remaining} | '
                         + ', '.join(notes))
        rare = False
        if hp:
            gold = dice.roll(15, 25) * self.rank
            rare = dice.roll(1, 4) == 1
            rune = Rune('Звезда' if rare else 'Свет маяка', self.rank + 1 + int(rare))
            hero.reward(50 * self.rank, gold, rune)
            lines.append(f'Победа! +{50*self.rank} опыта, +{gold} монет, {rune.name} +{rune.bonus}')
        else:
            lost = min(10, hero.gold)
            hero.gold -= lost
            lines.append(f'Поражение. Потеряно монет: {lost}.')
        return Report(hp > 0, lines, self.title, tactic.title, seed, self.final, rare)


class Manor(Location):
    title = 'Проклятый особняк'
    rank = 2

    def create_enemy(self):
        return HauntedFocus(Catalog().create('wind'))


class Forest(Location):
    title = 'Сумеречный лес'
    rank = 1

    def create_enemy(self):
        return Shadow()


class Bay(Location):
    title = 'Затонувшая бухта'
    rank = 2

    def create_enemy(self):
        return Phantom()


class Lighthouse(Location):
    final = True
    title = 'Погасший маяк'
    rank = 3

    def create_enemy(self):
        return Dragon()


LOCATIONS = (Forest(), Bay(), Manor(), Lighthouse())
