import argparse
import sys
from time import perf_counter

from src.io_utils import load_config, save_result
from src.optimizer import find_optimal_strategies


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Подбор учебной стратегии одного пит-стопа."
    )
    parser.add_argument("--input", required=True, help="Путь к JSON с гонкой")
    parser.add_argument("--output", required=True, help="Путь для результата")
    args = parser.parse_args()
    started_at = perf_counter()

    try:
        config = load_config(args.input)
        strategies, log = find_optimal_strategies(config)
        log["runtime_seconds"] = perf_counter() - started_at
        save_result(args.output, strategies, log)
    except (ValueError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    print(f"Режим: {config.pit_loss_mode}")
    print("Переменные решения:")
    print(f"Лучшее время: {log['best_total_time_seconds']:.2f} с")
    print("Оптимальные стратегии:")

    for strategy in strategies:
        print(
            f"- {strategy.first_tire} → {strategy.second_tire}, "
            f"пит-стоп после круга {strategy.stop_after_lap}; "
            f"{strategy.total_time_seconds:.2f} с"
        )

    print("Проверка ограничений: все выведенные планы допустимы (C1–C4).")
    print(
        f"Проверено кандидатов: {log['checked_strategies']}; "
        f"допустимых: {log['feasible_strategies']}"
    )
    print(f"Время расчёта: {log['runtime_seconds']:.6f} с")
    print(f"Результат сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
