import json
from dataclasses import asdict
from pathlib import Path

from .hero import Hero
from .items import Focus, Rune, Ward


def restore(data):
    fields = data.copy()
    for key, kind in [('focus', Focus), ('ward', Ward)]:
        item = fields[key]
        fields[key] = kind(item['name'], item['base'], [Rune(**r) for r in item['runes']])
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
        data[hero.name] = asdict(hero)
        temp = self.path.with_suffix('.json.tmp')
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        temp.replace(self.path)


class CachedRepository:
    """Кэш действует в пределах одного запуска игры."""
    def __init__(self, source):
        self.source = source
        self.cache = {}

    def names(self):
        return self.source.names()

    def find(self, name):
        if name not in self.cache:
            hero = self.source.find(name)
            if hero is None:
                return None
            self.cache[name] = hero
        return self.cache[name]

    def save(self, hero):
        self.source.save(hero)
        self.cache[hero.name] = hero
