# Данные проекта

`derived/pitnextlap_by_age.csv` — компактная сводка из Kaggle train.csv по
метке `PitNextLap` для Soft и Medium и возрастным группам шин.

Источник: Kaggle Playground Series S6E5, *Predicting F1 Pit Stops*:
<https://www.kaggle.com/competitions/playground-series-s6e5/data>.
Соревновательный набор вдохновлён F1 Strategy Dataset, но не идентичен ему.
У соревнования указана лицензия CC BY 4.0.

Полный CSV в репозитории не хранится. Для повторного расчёта положите файл в
`data/external/train.csv`; этот путь исключён из Git. Затем выполните
`python3 app/src/analyze_dataset.py` из корня репозитория. Скрипт использует
только стандартную библиотеку и не меняет исходный CSV.

Сводка является описательной. `PitNextLap` не равен оптимальному решению, а
сырые времена круга нельзя напрямую интерпретировать как деградацию без
очистки и контроля сопутствующих факторов.
