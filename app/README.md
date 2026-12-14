# Приложение Pitwall

Приложение содержит Python CLI и браузерный сайт. Python-зависимостей нет; список намеренно пустой и задокументирован в `requirements.txt`.

## Запуск CLI

Из папки `app/`:

```bash
python3 -m src.main --input data/race.json --output data/result.json
```

Формат входа и диапазоны описаны в `design/interface.md`; `data/race.json` — рабочий пример. При корректном вводе команда завершится с кодом 0, напечатает все оптимальные планы, время, проверки ограничений и счётчики, а также запишет JSON-результат. При ошибке ввода выводится причина и код завершения 1.

Тесты из `app/`:

```bash
python3 -m unittest discover -s tests
```

## Локальный сайт

Из корня репозитория:

```bash
python3 app/run_site.py
```

Скрипт раздаёт `app/site/` на localhost, выбирает свободный порт и открывает страницу в браузере. Сборка фронтенда и npm-зависимости не нужны.

## Вспомогательный анализ датасета

Сохраните Kaggle `train.csv` в `data/external/train.csv`, затем из корня проекта запустите:

```bash
python3 app/src/analyze_dataset.py
```

Скрипт обновит сводку `data/derived/pitnextlap_by_age.csv`. Полный исходный CSV в Git не добавляется.
