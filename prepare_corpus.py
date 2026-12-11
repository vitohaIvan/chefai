import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / 'data' / 'raw' / 'recipes' / 'unitools-recipes-v1.json'
OUTPUT_FILE = BASE_DIR / 'corpus.json'
SOURCE_COMMIT = '2f554073f7e730b18d707fe1164d18308f6ec16c'
SOURCE_URL = (
    'https://github.com/farcrak/unitools-recipes/blob/'
    f'{SOURCE_COMMIT}/unitools-recipes-v1.json'
)
UNITS = {
    'g': 'г',
    'kg': 'кг',
    'ml': 'мл',
    'l': 'л',
    'piece': 'шт.',
    'tsp': 'ч. л.',
    'tbsp': 'ст. л.'
}

SELECTED = [
    'spaghetti-carbonara',
    'risotto-alla-milanese',
    'ratatouille',
    'pad-thai',
    'bucatini-all-amatriciana',
    'sate-ayam',
    'sardinhas-assadas'
]

def recipe_to_text(recipe: dict) -> str:
    name = recipe['name']['ru']
    summary = recipe['summary']['ru']
    servings = recipe['baseServings']
    prep = recipe['prepMinutes']
    cook = recipe['cookMinutes']

    lines = [
        f'Название: {name}',
        summary,
        f'Количество порций: {servings}',
        f'Подготовка: {prep} мин.',
        f'Приготовление: {cook} мин.',
        f'Общее время: {prep + cook} мин.',
        'Ингредиенты:'
    ]

    for ingredient in recipe['ingredients']:
        ingredient_name = ingredient['name']['ru']
        quantity = ingredient['quantity']
        unit = ingredient['unit']

        if unit == 'toTaste':
            amount = 'по вкусу'
        elif quantity is None:
            amount = f'Количество не указано ({UNITS.get(unit, unit)})'
        else:
            amount = f'{quantity} {UNITS.get(unit, unit)}'

        line = f'- {ingredient_name}: {amount}'
        note = ingredient['note']
        if note is not None:
            line += f' ({note["ru"]})'

        lines.append(line)
    lines.append('Приготовление:')
    for i, step in enumerate(recipe['steps'], start=1):
        instruction = step['text']['ru']
        minutes = step['minutes']

        lines.append(f'{i}. {instruction} ({minutes} мин.)')
    return '\n'.join(lines)

def build_corpus() -> list[dict[str, str]]:
    if not INPUT_FILE.is_file():
        raise FileNotFoundError(f'Файл не найден: {INPUT_FILE}')
    with open(INPUT_FILE, 'r', encoding='utf-8') as file:
        data = json.load(file)

    records = []

    for recipe in data['recipes']:
        slug = recipe['slug']
        if slug not in SELECTED:
            continue
        record = {
            'id': f'F{len(records) + 1:02d}',
            'text': recipe_to_text(recipe),
            'source': f'UniTools World Recipes, slug={slug}: {SOURCE_URL}'
        }
        records.append(record)

    if len(records) != len(SELECTED):
        raise ValueError('Не все выбранные рецепты найдены')

    return records

def main() -> None:
    if SOURCE_COMMIT != '2f554073f7e730b18d707fe1164d18308f6ec16c':
        raise ValueError('Укажи SHA исходного датасета')

    records = build_corpus()
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as file:
        json.dump(records, file, ensure_ascii=False, indent=2)

    print(f'Создано фрагментов: {len(records)}')
    print(f'Корпус сохранён: {OUTPUT_FILE}')

if __name__ == '__main__':
    main()

