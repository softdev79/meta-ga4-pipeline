"""Helpers to print results."""
from __future__ import annotations


def percentile(values: list[float], p: float) -> float:
    """percentile(times, 99): 99% of the values are at most this large."""
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * p / 100))] if values else 0.0


def table(head: list[str], rows: list[list]) -> str:
    text = [[str(cell) for cell in row] for row in [head, *rows]]
    width = [max(len(row[i]) for row in text) for i in range(len(head))]
    lines = ["  ".join(cell.ljust(w) if i == 0 else cell.rjust(w) for i, (cell, w) in enumerate(zip(row, width))) for row in text]
    return "\n".join([lines[0], "-" * len(lines[0]), *lines[1:]])


def bars(values: list[float], labels: list[str], width: int = 50, unit: str = "") -> str:
    top = max([*values, 1e-9])
    pad = max(len(label) for label in labels)
    return "\n".join(f"{label.rjust(pad)} |{'#' * round(v / top * width):<{width}} {v:,.0f}{unit}" for label, v in zip(labels, values))
