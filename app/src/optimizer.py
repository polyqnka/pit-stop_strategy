from dataclasses import asdict, dataclass

from model import RaceConfig, Tire, stint_time


@dataclass(frozen=True)
class Strategy:
    first_tire: str
    second_tire: str
    stop_after_lap: int
    first_stint_laps: int
    second_stint_laps: int
    first_stint_time_seconds: float
    second_stint_time_seconds: float
    pit_loss_seconds: float
    total_time_seconds: float

    def to_dict(self) -> dict:
        return asdict(self)


def find_optimal_strategies(config: RaceConfig) -> tuple[list[Strategy], dict]:
    """Полным перебором ищет все равнооптимальные допустимые стратегии."""
    best_time = float("inf")
    best_strategies: list[Strategy] = []
    checked = 0
    feasible = 0
    epsilon = 1e-9

    tire_orders = [
        (config.tires[0], config.tires[1]),
        (config.tires[1], config.tires[0]),
    ]

    for first_tire, second_tire in tire_orders:
        for stop_after_lap in range(1, config.race_laps):
            checked += 1
            first_laps = stop_after_lap
            second_laps = config.race_laps - stop_after_lap

            if first_laps > first_tire.max_stint_laps:
                continue
            if second_laps > second_tire.max_stint_laps:
                continue

            feasible += 1
            first_time = stint_time(first_tire, first_laps)
            second_time = stint_time(second_tire, second_laps)
            total_time = (
                first_time + second_time + config.pit_loss_seconds
            )

            strategy = Strategy(
                first_tire=first_tire.name,
                second_tire=second_tire.name,
                stop_after_lap=stop_after_lap,
                first_stint_laps=first_laps,
                second_stint_laps=second_laps,
                first_stint_time_seconds=first_time,
                second_stint_time_seconds=second_time,
                pit_loss_seconds=config.pit_loss_seconds,
                total_time_seconds=total_time,
            )

            if total_time < best_time - epsilon:
                best_time = total_time
                best_strategies = [strategy]
            elif abs(total_time - best_time) <= epsilon:
                best_strategies.append(strategy)

    if not best_strategies:
        raise ValueError(
            "Нет допустимой стратегии: проверьте длину гонки "
            "и максимальный возраст комплектов."
        )

    log = {
        "checked_strategies": checked,
        "feasible_strategies": feasible,
        "pit_loss_mode": config.pit_loss_mode,
        "pit_loss_used_seconds": config.pit_loss_seconds,
        "best_total_time_seconds": best_time,
    }

    return best_strategies, log