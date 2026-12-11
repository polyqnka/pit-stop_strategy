import argparse
import sys

from src.io_utils import load_config, save_result
from src.optimizer import find_optimal_strategies


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Подбор учебной стратегии одного пит-стопа."
    )
    parser.add_argument("--input", required=True, help="Путь к JSON с гонкой")
    parser.add_argument("--output", required=True, help="Путь для результата")
    args = parser.parse_args()

    try:
        config = load_config(args.input)
        strategies, log = find_optimal_strategies(config)
        save_result(args.output, strategies, log)
    except (ValueError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    print(f"Режим: {config.pit_loss_mode}")
    print(f"Лучшее время: {log['best_total_time_seconds']:.2f} с")
    print("Оптимальные стратегии:")

    for strategy in strategies:
        print(
            f"- {strategy.first_tire} → {strategy.second_tire}, "
            f"пит-стоп после круга {strategy.stop_after_lap}; "
            f"{strategy.total_time_seconds:.2f} с"
        )

    print(f"Результат сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())