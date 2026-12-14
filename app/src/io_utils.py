import json
import math
from pathlib import Path

from .model import RaceConfig, Tire


def _is_finite_number(value) -> bool:
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _positive_number(value, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} должно быть числом.")
    if value <= 0:
        raise ValueError(f"{field_name} должно быть больше нуля.")
    if not _is_finite_number(value):
        raise ValueError(f"{field_name} должно быть конечным числом.")
    return float(value)


def load_config(path: str | Path) -> RaceConfig:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Файл не найден: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Некорректный JSON: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Корень JSON должен быть объектом.")

    race_laps = raw.get("race_laps")
    if isinstance(race_laps, bool) or not isinstance(race_laps, int):
        raise ValueError("race_laps должно быть целым числом.")
    if race_laps < 2:
        raise ValueError("race_laps должно быть не меньше 2.")

    pit_loss = raw.get("pit_loss_seconds")
    if not isinstance(pit_loss, dict):
        raise ValueError("pit_loss_seconds должен быть объектом.")

    pit_min = pit_loss.get("min")
    pit_max = pit_loss.get("max")
    for value, name in ((pit_min, "pit_loss_seconds.min"),
                        (pit_max, "pit_loss_seconds.max")):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} должно быть числом.")
        if not _is_finite_number(value):
            raise ValueError(f"{name} должно быть конечным числом.")
        if value < 0:
            raise ValueError(f"{name} не может быть отрицательным.")

    if pit_min > pit_max:
        raise ValueError("Минимум времени пит-стопа больше максимума.")

    mode = raw.get("pit_loss_mode")
    if mode not in {"expected", "guaranteed"}:
        raise ValueError(
            "pit_loss_mode должен быть expected или guaranteed."
        )

    raw_tires = raw.get("tires")
    if not isinstance(raw_tires, dict):
        raise ValueError("tires должен быть объектом.")
    if set(raw_tires) != {"soft", "medium"}:
        raise ValueError("В этой версии нужны ровно шины soft и medium.")

    tires = []
    for name in ("soft", "medium"):
        data = raw_tires[name]
        if not isinstance(data, dict):
            raise ValueError(f"Параметры tires.{name} должны быть объектом.")

        base = _positive_number(
            data.get("base_lap_time_seconds"),
            f"tires.{name}.base_lap_time_seconds",
        )

        degradation = data.get("degradation_seconds_per_lap")
        if (
            isinstance(degradation, bool)
            or not isinstance(degradation, (int, float))
            or degradation < 0
            or not _is_finite_number(degradation)
        ):
            raise ValueError(
                f"tires.{name}.degradation_seconds_per_lap "
                "должно быть неотрицательным числом."
            )

        max_stint = data.get("max_stint_laps")
        if isinstance(max_stint, bool) or not isinstance(max_stint, int):
            raise ValueError(
                f"tires.{name}.max_stint_laps должно быть целым числом."
            )
        if max_stint < 1:
            raise ValueError(
                f"tires.{name}.max_stint_laps должно быть больше нуля."
            )

        tires.append(
            Tire(
                name=name,
                base_lap_time_seconds=base,
                degradation_seconds_per_lap=float(degradation),
                max_stint_laps=max_stint,
            )
        )

    return RaceConfig(
        race_laps=race_laps,
        pit_loss_min_seconds=float(pit_min),
        pit_loss_max_seconds=float(pit_max),
        pit_loss_mode=mode,
        tires=(tires[0], tires[1]),
    )


def save_result(path: str | Path, strategies: list, log: dict) -> None:
    output = {
        "strategies": [strategy.to_dict() for strategy in strategies],
        "log": log,
        "constraints_check": "Все найденные стратегии допустимы.",
    }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
