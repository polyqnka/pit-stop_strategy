#!/usr/bin/env python3
"""Summarize next-lap pit-stop frequency by compound and tyre age."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


COMPOUNDS = ("SOFT", "MEDIUM")
BIN_WIDTH = 5
MAX_BIN_START = 36


def age_bin(age: float) -> tuple[int, str]:
    start = int((age - 1) // BIN_WIDTH) * BIN_WIDTH + 1
    if start >= MAX_BIN_START:
        return MAX_BIN_START, "36+"
    return start, f"{start}-{start + BIN_WIDTH - 1}"


def summarize(input_path: Path) -> list[dict[str, str | int]]:
    counts: dict[tuple[str, int], list[int]] = defaultdict(lambda: [0, 0])
    required = {"Compound", "TyreLife", "PitNextLap"}

    with input_path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            missing = sorted(required - set(reader.fieldnames or []))
            raise ValueError(f"В CSV отсутствуют обязательные столбцы: {', '.join(missing)}")

        for line_number, row in enumerate(reader, start=2):
            compound = (row.get("Compound") or "").strip().upper()
            if compound not in COMPOUNDS:
                continue
            try:
                age = float(row["TyreLife"])
                target = float(row["PitNextLap"])
            except (TypeError, ValueError):
                continue
            if age < 1 or target not in (0.0, 1.0):
                continue

            start, _ = age_bin(age)
            counts[(compound, start)][0] += 1
            counts[(compound, start)][1] += int(target)

    output: list[dict[str, str | int]] = []
    for compound in COMPOUNDS:
        for start in range(1, MAX_BIN_START + 1, BIN_WIDTH):
            total, pit_next = counts[(compound, start)]
            if not total:
                continue
            label = "36+" if start == MAX_BIN_START else f"{start}-{start + BIN_WIDTH - 1}"
            output.append({
                "compound": compound,
                "tyre_life_bin": label,
                "observations": total,
                "pit_next_lap_count": pit_next,
                "pit_next_lap_rate_percent": f"{100 * pit_next / total:.2f}",
            })
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/external/train.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/derived/pitnextlap_by_age.csv"))
    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(
            f"Не найден {args.input}. Сохраните Kaggle train.csv по этому пути "
            "или укажите путь через --input."
        )

    try:
        rows = summarize(args.input)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not rows:
        parser.error("Не найдено допустимых строк для Soft и Medium.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Сводка записана: {args.output} ({len(rows)} групп)")
    print("Исходный файл не изменён; отобраны только SOFT и MEDIUM.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
