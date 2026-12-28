from dataclasses import dataclass
from enum import Enum

from typing import Protocol

from .dice import Dice


class Action(Enum):
    NORMAL = ('обычный ход', 1, 1)
    POWER = ('натиск', 1.5, 1.5)
    GUARD = ('оборона', 0.5, 0.3)


class Tactic(Protocol):
    title: str

    def choose(self, hp: int, maximum: int) -> Action: ...


class Balanced:
    title = 'Баланс'

    def choose(self, hp, maximum):
        return Action.NORMAL


class Aggressive:
    title = 'Натиск'

    def choose(self, hp, maximum):
        return Action.POWER


class Cautious:
    title = 'Осторожность'

    def choose(self, hp, maximum):
        return Action.GUARD if hp <= maximum * 0.4 else Action.NORMAL


TACTICS = (Balanced(), Aggressive(), Cautious())


@dataclass
class Damage:
    amount: int
    notes: list[str]


class Handler:
    def __init__(self, following=None):
        self.following = following

    def handle(self, damage):
        self.reduce(damage)
        if damage.amount and self.following:
            self.following.handle(damage)

    def reduce(self, damage):
        raise NotImplementedError


class Evasion(Handler):
    def reduce(self, damage):
        if Dice().roll(1, 100) <= 15:
            damage.amount = 0
            damage.notes.append('уклонение')


class Armor(Handler):
    def __init__(self, power, following=None):
        super().__init__(following)
        self.power = power

    def reduce(self, damage):
        absorbed = min(damage.amount, self.power)
        damage.amount -= absorbed
        damage.notes.append(f'защита −{absorbed}')


class Barrier(Handler):
    def __init__(self, reserve):
        super().__init__()
        self.reserve = reserve

    def reduce(self, damage):
        absorbed = min(self.reserve, damage.amount)
        damage.amount -= absorbed
        self.reserve -= absorbed
        if absorbed:
            damage.notes.append(f'барьер −{absorbed}')


def defense(hero):
    barrier = Barrier(30) if hero.role == 'Маг' else None
    armor = Armor(hero.ward.power, barrier)
    return Evasion(armor) if hero.role == 'Следопыт' else armor


@dataclass(frozen=True)
class Round:
    turn: int
    action: str
    hero_hp: int
    enemy_hp: int
    notes: tuple[str, ...]


def fight(hero, enemy, tactic: Tactic) -> tuple[bool, list[Round]]:
    hp, remaining = hero.health, enemy.health
    protection = defense(hero)
    rounds = []
    turn = 0
    while hp and remaining:
        turn += 1
        action, outgoing, incoming = tactic.choose(hp, hero.health).value
        hit = max(1, int(hero.attack(turn) * outgoing))
        remaining = max(0, remaining - hit)
        notes = []
        if remaining:
            damage = Damage(int(enemy.attack(turn) * incoming), notes)
            protection.handle(damage)
            hp = max(0, hp - damage.amount)
        rounds.append(Round(turn, action, hp, remaining, tuple(notes)))
    return hp > 0, rounds
