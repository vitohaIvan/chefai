import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / '.env')

api_key = os.getenv('LLM_API_KEY')
base_url = os.getenv('LLM_BASE_URL')
embedding_model = os.getenv('EMBEDDING_MODEL')

if not api_key or not base_url or not embedding_model:
    raise RuntimeError('Не заполнены настройки в .env')

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

def embed(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(
        model=embedding_model,
        input=texts,
        encoding_format='float',
        extra_body={'input_type': 'passage'})
    items = sorted(
        response.data,
        key=lambda item: item.index)
    if [item.index for item in items] != list(range(len(texts))):
        raise ValueError('Ответ не соответствует входным текстам!')
    return [item.embedding for item in items]

def main() -> None:
    vectors = embed(['Спагетти с яйцами и сыром'])

    vector = vectors[0]

    if not vector:
        raise ValueError('Получен пустой эмбеддинг')

    print(f'Модель: {embedding_model}')
    print(f'Размерность: {len(vector)}')
    print(f'Первые 5 координат: {vector[:5]}')
    
if __name__ == '__main__':
    main()