from dataclasses import dataclass


@dataclass(frozen=True)
class Tire:
    name: str
    base_lap_time_seconds: float
    degradation_seconds_per_lap: float
    max_stint_laps: int


@dataclass(frozen=True)
class RaceConfig:
    race_laps: int
    pit_loss_min_seconds: float
    pit_loss_max_seconds: float
    pit_loss_mode: str
    tires: tuple[Tire, Tire]

    @property
    def pit_loss_seconds(self) -> float:
        if self.pit_loss_mode == "expected":
            return (self.pit_loss_min_seconds + self.pit_loss_max_seconds) / 2
        return self.pit_loss_max_seconds


def stint_time(tire: Tire, laps: int) -> float:
    """Суммарное время отрезка на одном комплекте шин."""
    if laps < 1:
        raise ValueError("Длина отрезка должна быть не меньше одного круга.")

    wear = tire.degradation_seconds_per_lap * laps * (laps - 1) / 2
    return laps * tire.base_lap_time_seconds + wear