from pathlib import Path
from tempfile import TemporaryDirectory

from labs.lab4.combat import Armor, Barrier, Damage, TACTICS
from labs.lab4.game import GameFacade
from labs.lab4.storage import FileRepository
from labs.lab4.world import Armored, Manor, Shadow, Windfury
from labs.lab4.items import Dice


def main():
    print('1. Декоратор')
    base = Shadow()
    elite = Windfury(Armored(base))
    for enemy in (base, elite):
        Dice().reseed(7)
        print(enemy.name, '| здоровье', enemy.health, '| ход 3, сила', enemy.attack(3))

    print('\n2. Адаптер')
    enemy = Manor().create_enemy()
    print(enemy.focus, '→', enemy.name, '| здоровье', enemy.health,
          '| ходы 1 и 2:', enemy.attack(1), enemy.attack(2))

    print('\n3. Стратегия')
    for tactic in TACTICS:
        print(tactic.title, '| полное здоровье:', tactic.choose(100, 100).value[0],
              '| 30% здоровья:', tactic.choose(30, 100).value[0])

    print('\n4. Цепочка обязанностей')
    chain = Armor(5, Barrier(10))
    for amount in (4, 12, 12):
        damage = Damage(amount, [])
        chain.handle(damage)
        print(amount, '→', ', '.join(damage.notes), '→ остаток', damage.amount)

    # Демонстрация работает отдельно от пользовательских сохранений.
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'heroes.json'
        game = GameFacade(path)
        game.start('Мира', 0)
        print('\n5. Фасад')
        report = game.expedition(0, 2, 7)
        print(*report.lines, sep='\n')

        print('\n6. Наблюдатель')
        print('Достижения:', ', '.join(game.hero.achievements))
        print('Журнал:', *game.journal.entries)

        print('\n7. Заместитель')
        file = FileRepository(path)
        print('Один объект при двух чтениях файла:', file.find('Мира') is file.find('Мира'))
        print('Один объект с кэшем:', game.repo.find('Мира') is game.repo.find('Мира'))
        game.equip(0, 1)
        print('Усиленная защита из файла:', file.find('Мира').ward)


if __name__ == '__main__':
    main()
