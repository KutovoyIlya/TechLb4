from .dice import Dice
from .merchant import Merchant

from .combat import TACTICS
from .hero import HeroBuilder
from .items import Catalog, KITS
from .storage import CachedRepository, FileRepository
from .world import LOCATIONS, create_locations


class Publisher:
    def __init__(self):
        self.listeners = []

    def subscribe(self, listener):
        if listener not in self.listeners:
            self.listeners.append(listener)

    def unsubscribe(self, listener):
        self.listeners.remove(listener)

    def publish(self, hero, report=None):
        for listener in tuple(self.listeners):
            listener.update(hero, report)


class Achievements:
    def update(self, hero, report):
        awards = []
        if report and report.victory:
            awards.append('Первая победа')
            if report.rare:
                awards.append('Счастливчик')
            if report.final:
                awards.append('Драконоборец')
        if hero.level >= 5:
            awards.append('Ветеран')
        for award in awards:
            if award not in hero.achievements:
                hero.achievements.append(award)


class Journal:
    def __init__(self):
        self.entries = []

    def update(self, hero, report):
        if report:
            outcome = 'победа' if report.victory else 'поражение'
            self.entries.append(f'{hero.name} · {report.place} · {report.tactic} · '
                                f'сид {report.seed} · {outcome}')


class GameFacade:
    roles = [k.title for k in KITS]
    places = [loc.title for loc in LOCATIONS]
    tactics = [t.title for t in TACTICS]

    def __init__(self, path):
        self.catalog = Catalog()
        self.locations = create_locations(self.catalog)
        self.merchant = Merchant(self.catalog)
        self.repo = CachedRepository(FileRepository(path))
        self.events = Publisher()
        self.journal = Journal()
        self.events.subscribe(Achievements())
        self.events.subscribe(self.journal)
        self.hero = None

    def names(self):
        return self.repo.names()

    def start(self, name, role):
        if name.strip() in self.names():
            raise ValueError('Имя уже занято')
        kit = KITS[role](self.catalog)
        hero = HeroBuilder().named(name).with_kit(kit).build()
        self.repo.save(hero)
        self.journal.entries.clear()
        self.hero = hero

    def load(self, name):
        hero = self.repo.find(name)
        if hero is None:
            raise ValueError('Герой не найден')
        self.journal.entries.clear()
        self.hero = hero

    def expedition(self, place, tactic, seed=None):
        if seed is None:
            seed = Dice().next_seed()
        report = self.locations[place].explore(self.hero, seed, TACTICS[tactic])
        self.events.publish(self.hero, report)
        self.repo.save(self.hero)
        return report

    def train(self):
        self.hero.train()
        self.events.publish(self.hero)
        self.repo.save(self.hero)

    def equip(self, index, target):
        self.hero.apply_rune(index, (self.hero.focus, self.hero.ward)[target])
        self.repo.save(self.hero)

    def goods(self):
        return [self.catalog.create(key) for key in self.merchant.stock]

    def buy(self, index):
        item = self.merchant.buy(self.hero, self.merchant.stock[index])
        self.repo.save(self.hero)
        return item

    def sell_price(self, item):
        return self.merchant.sell_price(item)

    def sell(self, index):
        price = self.merchant.sell(self.hero, index)
        self.repo.save(self.hero)
        return price

    def change_equipment(self, index):
        self.hero.equip(index)
        self.repo.save(self.hero)
