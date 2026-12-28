import json
from dataclasses import asdict
from pathlib import Path
from typing import Protocol

from .hero import Hero
from .items import Focus, Rune, Ward, MoonSphere, WindCrystal, Item


ITEM_TYPES = {cls.__name__: cls for cls in (Focus, Ward, MoonSphere, WindCrystal)}


class HeroRepository(Protocol):
    def names(self) -> list[str]: ...
    def find(self, name: str) -> Hero | None: ...
    def save(self, hero: Hero) -> None: ...


def serialize(hero: Hero) -> dict:
    data = asdict(hero)
    for key in ('focus', 'ward'):
        data[key]['kind'] = type(getattr(hero, key)).__name__
    for entry, item in zip(data['inventory'], hero.inventory):
        entry['kind'] = type(item).__name__
    return data


def restore_item(data, expected):
    # Старые сохранения не содержали типа предмета.
    kind = ITEM_TYPES.get(data.get('kind', expected.__name__))
    if kind is None or not issubclass(kind, expected) or data['base'] <= 0:
        raise ValueError('Неверное снаряжение')
    return kind(data['name'], data['base'], [Rune(**r) for r in data['runes']])


def restore(data):
    fields = data.copy()
    legacy = {'Следопыт': WindCrystal, 'Маг': MoonSphere}
    focus = fields['focus']
    expected = Focus if 'kind' in focus else legacy.get(fields['role'], Focus)
    fields['focus'] = restore_item(focus, expected)
    fields['ward'] = restore_item(fields['ward'], Ward)
    fields['inventory'] = [restore_item(i, Item) for i in fields.get('inventory', [])]
    fields['bag'] = [Rune(**r) for r in fields['bag']]
    return Hero(**fields)


class FileRepository:
    def __init__(self, path):
        self.path = Path(path)

    def read(self):
        if not self.path.exists():
            return {}
        data = json.loads(self.path.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Неверный формат сохранений')
        return data

    def names(self):
        return list(self.read())

    def find(self, name):
        data = self.read()
        return restore(data[name]) if name in data else None

    def save(self, hero):
        data = self.read()
        data[hero.name] = serialize(hero)
        temp = self.path.with_suffix('.json.tmp')
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        temp.replace(self.path)


class CachedRepository:
    def __init__(self, source: HeroRepository):
        self.source = source
        self.cache = {}
        self._names = None

    def names(self):
        if self._names is None:
            self._names = self.source.names()
        return self._names.copy()

    def find(self, name):
        if name not in self.cache:
            hero = self.source.find(name)
            self.cache[name] = hero
        return self.cache[name]

    def save(self, hero):
        self.source.save(hero)
        self.cache[hero.name] = hero
        if self._names is not None and hero.name not in self._names:
            self._names.append(hero.name)
