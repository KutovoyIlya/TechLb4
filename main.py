from pathlib import Path

from labs.lab4.game import GameFacade


def choose(options):
    for i, label in enumerate(options, 1):
        print(f'{i}. {label}')
    while True:
        answer = input('Выбор > ').strip()
        for i in range(len(options)):
            if answer == str(i + 1):
                return i
        print('Введите номер из списка.')


def main():
    game = GameFacade(Path(__file__).with_name('heroes.json'))
    print('ПОГАСШИЙ МАЯК · Победите дракона и верните свет в бухту.')
    names = game.names()
    while True:
        choice = choose(['Создать героя'] + ['Продолжить — ' + n for n in names] + ['Выход'])
        if choice == len(names) + 1:
            return
        if choice:
            game.load(names[choice - 1])
            break
        name = input('Имя героя > ').strip()
        if not name or name in names:
            print('Введите новое непустое имя.')
            continue
        game.start(name, choose(game.roles))
        break

    hero = game.hero
    print('Начните с леса. Здоровье восстанавливается после боя. Прогресс сохраняется автоматически.')
    while True:
        print(f'\n{hero} | Рун в сумке: {len(hero.bag)}')
        print('Достижения:', ', '.join(hero.achievements) or 'пока нет')
        choice = choose(['Экспедиция', 'Применить руну', 'Тренировка за 40 монет',
                         'Журнал текущего сеанса', 'Выход'])
        if choice == 0:
            place = choose(game.places)
            tactic = choose(game.tactics)
            raw = input('Сид боя (Enter — случайный) > ').strip()
            try:
                seed = int(raw) if raw else None
            except ValueError:
                print('Сид должен быть целым числом.')
                continue
            report = game.expedition(place, tactic, seed)
            print(*report.lines, sep='\n')
            if report.victory and report.final:
                print('Маяк зажжён! Корабли снова видят путь домой.')
        elif choice == 1:
            if not hero.bag:
                print('Руны можно получить за победы.')
                continue
            index = choose([f'{r.name} +{r.bonus}' for r in hero.bag])
            game.equip(index, choose(['Повысить силу', 'Усилить защиту']))
        elif choice == 2:
            if hero.gold < 40:
                print('Нужно 40 монет.')
            else:
                game.train()
        elif choice == 3:
            print(*game.journal.entries or ['Экспедиций пока нет.'], sep='\n')
        else:
            return


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nИгра завершена.')
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print('Проверьте файл сохранений heroes.json:', error)
