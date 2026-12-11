# Приложение Pitwall

В приложении есть файловый Python CLI и браузерный сайт. Внешние библиотеки
не требуются.

## CLI

Из `app/`:

```bash
python3 -m src.main --input data/race.json --output data/result.json
```

## Сайт

Из корня репозитория:

```bash
python3 app/run_site.py
```

Запускатель раздаёт `app/site/` на localhost и открывает страницу в браузере.
Сборка фронтенда не нужна.

## Вспомогательный анализ датасета

Положите Kaggle `train.csv` в `data/external/train.csv`, затем из корня
репозитория запустите:

```bash
python3 app/src/analyze_dataset.py
```
