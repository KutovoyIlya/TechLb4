from .hero import Hero
from .items import Catalog, Item


class Merchant:
    stock = ('shell', 'tide', 'beacon')

    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    def buy(self, hero: Hero, key: str) -> Item:
        if key not in self.stock:
            raise ValueError('Нет такого товара')
        item = self.catalog.create(key)
        if hero.gold < item.price:
            raise ValueError('Недостаточно монет')
        hero.gold -= item.price
        hero.inventory.append(item)
        return item

    @staticmethod
    def sell_price(item: Item) -> int:
        return item.price // 2

    def sell(self, hero: Hero, index: int) -> int:
        item = hero.inventory.pop(index)
        price = self.sell_price(item)
        hero.gold += price
        return price
