import unittest

from src.model import RaceConfig, Tire, stint_time
from src.optimizer import find_optimal_strategies


def sample_config(mode="expected", race_laps=40):
    return RaceConfig(
        race_laps=race_laps,
        pit_loss_min_seconds=18,
        pit_loss_max_seconds=22,
        pit_loss_mode=mode,
        tires=(
            Tire("soft", 90.0, 0.25, 20),
            Tire("medium", 91.0, 0.10, 30),
        ),
    )


class OptimizerTests(unittest.TestCase):
    def test_stint_time(self):
        soft = Tire("soft", 90.0, 0.25, 20)
        self.assertAlmostEqual(stint_time(soft, 14), 1282.75)

    def test_expected_optimum(self):
        strategies, log = find_optimal_strategies(sample_config())
        self.assertAlmostEqual(log["best_total_time_seconds"], 3701.25)
        self.assertEqual(len(strategies), 4)

    def test_guaranteed_mode_adds_two_seconds(self):
        _, expected_log = find_optimal_strategies(sample_config("expected"))
        _, guaranteed_log = find_optimal_strategies(
            sample_config("guaranteed")
        )
        self.assertAlmostEqual(
            guaranteed_log["best_total_time_seconds"]
            - expected_log["best_total_time_seconds"],
            2.0,
        )

    def test_infeasible_race(self):
        with self.assertRaises(ValueError):
            find_optimal_strategies(sample_config(race_laps=60))


if __name__ == "__main__":
    unittest.main()