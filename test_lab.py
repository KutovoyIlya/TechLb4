from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from labs.lab4.combat import Action, Armor, Barrier, Cautious, Damage, Evasion
from labs.lab4.game import GameFacade
from labs.lab4.items import Dice
from labs.lab4.world import Armored, Manor, Shadow, Windfury


class LabTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'heroes.json'
        self.game = GameFacade(self.path)
        self.game.start('Илья', 0)

    def test_decorator(self):
        base = Shadow()
        enemy = Windfury(Armored(base))
        self.assertEqual((base.health, enemy.health), (50, 70))
        with patch.object(Dice, 'roll', return_value=0):
            self.assertEqual((enemy.attack(2), enemy.attack(3)), (10, 20))

    def test_adapter(self):
        enemy = Manor().create_enemy()
        self.assertEqual(enemy.health, 6 * enemy.focus.power)
        self.assertEqual(enemy.attack(2), enemy.focus.power + 4)

    def test_proxy(self):
        repo = GameFacade(self.path).repo
        with patch.object(repo.source, 'find', wraps=repo.source.find) as read:
            self.assertIs(repo.find('Илья'), repo.find('Илья'))
            read.assert_called_once_with('Илья')

    def test_strategy_boundary(self):
        self.assertEqual(Cautious().choose(40, 100), Action.GUARD)
        self.assertEqual(Cautious().choose(41, 100), Action.NORMAL)

    def test_chain_stops(self):
        barrier = Barrier(10)
        damage = Damage(50, [])
        with patch.object(Dice, 'roll', return_value=1):
            Evasion(Armor(5, barrier)).handle(damage)
        self.assertEqual((damage.amount, barrier.reserve), (0, 10))

    def test_barrier_depletes(self):
        chain = Armor(5, Barrier(10))
        for expected in (0, 4):
            damage = Damage(12, [])
            chain.handle(damage)
            self.assertEqual(damage.amount, expected)

    def test_observers(self):
        g = self.game
        g.expedition(0, 0, 7)
        g.events.unsubscribe(g.journal)
        g.expedition(0, 0, 7)
        self.assertEqual(len(g.journal.entries), 1)
        self.assertEqual(g.hero.achievements.count('Первая победа'), 1)

    def test_replay(self):
        first = self.game.expedition(0, 1, 5)
        self.game.start('Мира', 0)
        second = self.game.expedition(0, 1, 5)
        self.assertEqual(first.lines[-1], second.lines[-1])

    def test_duplicate_name(self):
        with self.assertRaises(ValueError):
            self.game.start(' Илья ', 1)

    def test_corrupt_file_preserved(self):
        self.path.write_text('{', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.game.repo.save(self.game.hero)
        self.assertEqual(self.path.read_text(), '{')

    def test_campaign_and_reload(self):
        g = self.game
        self.assertFalse(g.expedition(3, 0, 7).victory)
        for place in (0, 0, 1, 2, 3):
            self.assertTrue(g.expedition(place, 0, 7).victory)
            g.equip(0, 1)
            if g.hero.gold >= 40:
                g.train()
        self.assertIn('Драконоборец', g.hero.achievements)
        self.assertIn('Ветеран', g.hero.achievements)
        loaded = GameFacade(self.path)
        loaded.load('Илья')
        self.assertEqual(g.hero, loaded.hero)

    def test_inventory_roundtrip(self):
        from labs.lab4.items import WindCrystal

        game = self.game
        game.start('Лучник', 1)
        game.hero.gold = 100
        bought = game.buy(1)
        game.change_equipment(0)
        loaded = GameFacade(self.path)
        loaded.load('Лучник')
        self.assertEqual(loaded.hero.focus, bought)
        self.assertIsInstance(loaded.hero.inventory[0], WindCrystal)
        loaded.change_equipment(0)
        self.assertEqual(loaded.sell(0), bought.price // 2)
        game = GameFacade(self.path)
        game.load('Лучник')
        self.assertIsInstance(game.hero.focus, WindCrystal)
        self.assertEqual(game.hero.inventory, [])
        self.assertEqual(game.hero.gold, 55)

    def test_legacy_save(self):
        import json
        from labs.lab4.items import MoonSphere

        self.game.start('Мира', 2)
        data = json.loads(self.path.read_text(encoding='utf-8'))
        hero = data['Мира']
        del hero['inventory'], hero['focus']['kind'], hero['ward']['kind']
        self.path.write_text(json.dumps(data), encoding='utf-8')
        game = GameFacade(self.path)
        game.load('Мира')
        self.assertIsInstance(game.hero.focus, MoonSphere)
        self.assertEqual(game.hero.inventory, [])

    def test_names_cache(self):
        repo = GameFacade(self.path).repo
        with patch.object(repo.source, 'names', wraps=repo.source.names) as read:
            repo.names().clear()
            self.assertEqual(repo.names(), ['Илья'])
            read.assert_called_once()

    def test_journal_and_replay(self):
        game = self.game
        first = game.expedition(2, 2, 42)
        game.start('Мира', 0)
        self.assertFalse(game.journal.entries)
        self.assertEqual(first, game.expedition(2, 2, 42))
