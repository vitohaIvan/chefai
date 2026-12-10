import json
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TLDR_DIR = BASE_DIR / 'data' / 'raw' / 'tldr'
OUTPUT_FILE = BASE_DIR / 'corpus.json'

COMMANDS = ['ls', 'find', 'grep', 'cp', 'chmod']

def find_page(command: str) -> Path:
    for folder in ['linux', 'common']:
        path = TLDR_DIR / 'pages' / folder / f'{command}.md'

        if path.is_file():
            return path
    raise FileNotFoundError(
        f'Документация для {command} не найдена')

def get_source_commit() -> str:
    result = subprocess.run(
        ['git', 'rev-parse', 'HEAD'],
        cwd=TLDR_DIR,
        capture_output=True,
        text=True,
        check=True
    )

def build_corpus() -> list[dict[str,str]]:
    commit = get_source_commit
    records = []

    for i, command in enumerate(COMMANDS, start=1):
        path = find_page(command)
        text = path.read_text(encoding='utf-8')

        if not text.strip():
            raise ValueError(f'Пустой файл {path}')

        relative_path = path.relative_to(TLDR_DIR).as_posix()

        url = (
            'https://github.com/tldr-pages/tldr/blob/'
            f'{commit}/{relative_path}'
        )

        record = {
            'id': f'F{i:02d}',
            'text': text,
            'source': f'TLDR Pages, {command}: {url}'
        }

        records.append(record)

    return records

def main():
    records = build_corpus()

    with OUTPUT_FILE.open('w', encoding='utf-8',) as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2
        )
        
    print(f'Создан корпус: {OUTPUT_FILE}')
    print(f'Количество фрагментов: {len(records)}')

    for record in records:
        print(record['id'], record['source'])


if __name__ == '__main__':
    main()