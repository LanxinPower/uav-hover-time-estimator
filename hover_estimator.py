#!/usr/bin/env python3
"""UAV Hover Time Estimator & Bare-Cell Stack Calculator.

Mirrors the calculation logic of the Lanxin Power online UAV Hover Time Calculator
(https://www.lanxinpower.com/tools/uav-hover-time-calculator/) and adds nominal
6S/12S/14S bare-cell stack screening using published catalog parameters.

Engineering note: All outputs are scenario comparisons based on stated assumptions,
excluding BMS, busbars, wiring, enclosure mass, propulsion losses, and voltage sag.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Iterable, Optional

DATA_FILE = Path(__file__).resolve().parent / "data" / "sample_cells.csv"


@dataclass(frozen=True)
class HoverInput:
    capacity_ah: float
    reserve_percent: float
    current_a: float
    target_minutes: float
    payload_kg: Optional[float] = None


@dataclass(frozen=True)
class HoverResult:
    net_capacity_ah: float
    hover_minutes: float
    margin_minutes: float
    max_average_current_a: float


def round_tenth(value: float) -> float:
    """Round half-away-from-zero to 1 decimal place to match web calculator display."""
    d = Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(d)


def calculate_hover(inp: HoverInput) -> HoverResult:
    """Compute net usable capacity, estimated hover time, margin, and max current."""
    if inp.capacity_ah <= 0:
        raise ValueError("capacity_ah must be > 0")
    if not (0 <= inp.reserve_percent < 100):
        raise ValueError("reserve_percent must be >= 0 and < 100")
    if inp.current_a <= 0:
        raise ValueError("current_a must be > 0")
    if inp.target_minutes <= 0:
        raise ValueError("target_minutes must be > 0")

    net_capacity = inp.capacity_ah * (1.0 - inp.reserve_percent / 100.0)
    hover_minutes = (net_capacity / inp.current_a) * 60.0
    margin_minutes = hover_minutes - inp.target_minutes
    max_avg_current = (net_capacity * 60.0) / inp.target_minutes
    return HoverResult(
        net_capacity_ah=net_capacity,
        hover_minutes=hover_minutes,
        margin_minutes=margin_minutes,
        max_average_current_a=max_avg_current,
    )


def format_condition_summary(label: str, inp: HoverInput, res: HoverResult) -> str:
    """Format a human-readable engineering summary matching the web calculator."""
    hover_r = round_tenth(res.hover_minutes)
    margin_r = round_tenth(abs(res.margin_minutes))
    direction = "min short" if res.margin_minutes < 0 else "min to spare"

    def clean_num(v: float) -> str:
        return f"{v:g}"

    line = (
        f"Condition {label}: target {clean_num(inp.target_minutes)} min at "
        f"{clean_num(inp.current_a)} A average; estimated hover {hover_r:.1f} min "
        f"({margin_r:.1f} {direction})."
    )
    if inp.payload_kg is not None:
        line += f" Payload: {clean_num(inp.payload_kg)} kg."
    return line


def load_sample_cells(path: Path = DATA_FILE) -> dict[str, dict[str, str]]:
    """Load published reference cells keyed by uppercase MPN."""
    cells: dict[str, dict[str, str]] = {}
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cells[row["mpn"].strip().upper()] = row
    return cells


def calculate_bare_stack(cell: dict[str, str], series_count: int) -> dict[str, str]:
    """Compute exact Decimal nominal 1P bare-cell stack figures (excluding pack hardware)."""
    if series_count <= 0:
        raise ValueError("series_count must be > 0")

    s = Decimal(series_count)
    cap = Decimal(cell["capacity_ah"])
    volt = Decimal(cell["nominal_voltage_v"])
    cont_c = Decimal(cell["max_continuous_c"])

    stack_v = s * volt
    stack_kwh = (s * volt * cap) / Decimal("1000")
    cont_a = cap * cont_c

    weight_str = "Confirm via datasheet"
    if cell["cell_weight_g"] and cell["cell_weight_g"] != "Confirm via datasheet":
        w_g = Decimal(cell["cell_weight_g"])
        tol_g = Decimal(cell["weight_tolerance_g"])
        stack_kg = (s * w_g) / Decimal("1000")
        tol_kg = (s * tol_g) / Decimal("1000")
        weight_str = f"{stack_kg:.3f} ± {tol_kg:.3f} kg"

    return {
        "mpn": cell["mpn"],
        "series": cell["series"],
        "architecture": cell["architecture"],
        "config": f"{series_count}S1P",
        "nominal_voltage": f"{stack_v.normalize():f} V",
        "nominal_energy": f"{stack_kwh:.4f} kWh",
        "bare_cell_weight": weight_str,
        "max_continuous_a": f"{cont_c.normalize():f}C ({cont_a.normalize():f} A)",
        "specific_energy": cell["cell_specific_energy_wh_kg"],
        "spec_url": cell["spec_url"],
    }


def print_stack_table(models: Iterable[str], series_count: int) -> None:
    cells = load_sample_cells()
    rows = []
    for mpn in models:
        key = mpn.strip().upper()
        if key not in cells:
            available = ", ".join(sorted(cells))
            raise SystemExit(f"Unknown model '{mpn}'. Available sample models: {available}")
        rows.append(calculate_bare_stack(cells[key], series_count))

    print(f"\nNominal {series_count}S1P Bare-Cell Stack Screening (1P arithmetic; excludes BMS/enclosure):")
    print("-" * 108)
    print(f"{'Model (MPN)':<15} {'Series':<9} {'Voltage':<9} {'Energy':<12} {'Bare Weight':<22} {'Max Cont.':<14} {'Cell Wh/kg'}")
    print("-" * 108)
    for r in rows:
        print(
            f"{r['mpn']:<15} {r['series']:<9} {r['nominal_voltage']:<9} "
            f"{r['nominal_energy']:<12} {r['bare_cell_weight']:<22} "
            f"{r['max_continuous_a']:<14} {r['specific_energy']}"
        )
    print("-" * 108)
    print("Note: Bare-cell calculations exclude BMS, busbars, housing, cooling, and landing reserve.\n")


def parse_series_arg(value: str) -> int:
    cleaned = value.strip().upper().rstrip("S")
    count = int(cleaned)
    if count <= 0:
        raise argparse.ArgumentTypeError("Series count must be positive (e.g., 6S, 12S, 14S)")
    return count


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Estimate UAV hover time or compare nominal bare-cell stacks."
    )
    parser.add_argument("--capacity", type=float, help="Pack capacity in Ah (e.g., 39)")
    parser.add_argument("--reserve", type=float, default=20.0, help="Landing reserve %% (default: 20)")
    parser.add_argument("--current", type=float, help="Average hover current in A (e.g., 60)")
    parser.add_argument("--target", type=float, default=30.0, help="Target hover time in minutes (default: 30)")
    parser.add_argument("--payload", type=float, default=None, help="Optional payload mass in kg")
    parser.add_argument("--stack", type=parse_series_arg, help="Series count for bare-cell stack screening (e.g., 6S, 12S, 14S)")
    parser.add_argument("--models", nargs="+", help="Model MPNs from data/sample_cells.csv to compare")

    args = parser.parse_args(argv)

    if args.stack:
        models = args.models or ["ER087187H040A", "ER087187H039B", "ER087187H031A"]
        print_stack_table(models, args.stack)
        return 0

    if args.capacity is not None or args.current is not None:
        if args.capacity is None or args.current is None:
            parser.error("Provide both --capacity and --current for a custom hover estimate.")
        inp = HoverInput(
            capacity_ah=args.capacity,
            reserve_percent=args.reserve,
            current_a=args.current,
            target_minutes=args.target,
            payload_kg=args.payload,
        )
        res = calculate_hover(inp)
        print(format_condition_summary("Custom", inp, res))
        print(f"  Net usable capacity : {round_tenth(res.net_capacity_ah):.1f} Ah")
        print(f"  Max avg current     : {round_tenth(res.max_average_current_a):.1f} A")
        return 0

    # Default A/B benchmark matching https://www.lanxinpower.com/tools/uav-hover-time-calculator/
    defaults = [
        ("A", HoverInput(capacity_ah=39, reserve_percent=20, current_a=60, target_minutes=30, payload_kg=2)),
        ("B", HoverInput(capacity_ah=39, reserve_percent=20, current_a=80, target_minutes=30, payload_kg=5)),
    ]
    for label, inp in defaults:
        res = calculate_hover(inp)
        print(format_condition_summary(label, inp, res))
        print(f"  Net usable capacity : {round_tenth(res.net_capacity_ah):.1f} Ah")
        print(f"  Max avg current     : {round_tenth(res.max_average_current_a):.1f} A")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
