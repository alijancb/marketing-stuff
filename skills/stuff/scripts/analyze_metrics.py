#!/usr/bin/env python3
"""Descriptive marketing CSV totals. Local files only; no external dependencies.

Usage: python3 analyze_metrics.py metrics.csv
Rows must be nonoverlapping and use matching definitions and windows. Monetary
values use major currency units. Blank or absent values remain unknown. This
helper cannot establish attribution, incrementality, profit, or significance.
"""

import argparse
import csv
from decimal import Decimal
import json
import math
from pathlib import Path
import re
import sys


METRICS = ("impressions", "clicks", "conversions", "new_customers", "spend", "revenue")
COUNTS = {"impressions", "clicks", "new_customers"}
DIMENSIONS = {"date", "campaign", "channel", "platform", "ad_group", "ad_set", "ad", "segment", "row_id"}
UNITS = {"currency", "money_unit"}
RATIOS = {
    "clicks_per_impression": ("clicks", "impressions"),
    "spend_per_click": ("spend", "clicks"),
    "conversion_events_per_click": ("conversions", "clicks"),
    "spend_per_conversion_event": ("spend", "conversions"),
    "revenue_roas": ("revenue", "spend"),
    "paid_spend_per_new_customer": ("spend", "new_customers"),
}
NUMBER = re.compile(r"\d+(?:\.\d+)?\Z", flags=re.ASCII)


def parse_number(raw, name, row):
    value = raw.strip()
    if not value:
        return None
    if not NUMBER.fullmatch(value):
        raise ValueError(f"Row {row}: {name} must be a nonnegative plain decimal; got {value!r}")
    exact = Decimal(value)
    number = float(exact)
    if not math.isfinite(number) or (number == 0 and exact != 0):
        raise ValueError(f"Row {row}: {name} is outside supported numeric precision")
    if name in COUNTS and exact != exact.to_integral_value():
        raise ValueError(f"Row {row}: {name} must be an integer count")
    return number


def analyze(stream):
    reader = csv.reader(stream, strict=True)
    try:
        header = next(reader)
    except StopIteration:
        raise ValueError("CSV is empty") from None
    header = [name.strip().lstrip("\ufeff") for name in header]
    if not all(header) or len(header) != len(set(header)):
        raise ValueError("Column names must be nonempty and unique")
    unsupported = set(header) - set(METRICS) - DIMENSIONS - UNITS
    if unsupported:
        raise ValueError("Unsupported columns; normalize the CSV first: " + ", ".join(sorted(unsupported)))
    present = [name for name in METRICS if name in header]
    if not present:
        raise ValueError("CSV contains no supported metric columns")
    monetary = bool({"spend", "revenue"} & set(present))
    if monetary and "currency" not in header:
        raise ValueError("Monetary columns require a currency column (for example USD)")

    values = {name: [] for name in present}
    currencies = set()
    money_units = set()
    rows = 0
    for fields in reader:
        if not fields:
            continue
        line = reader.line_num
        if len(fields) != len(header):
            raise ValueError(f"Row {line}: expected {len(header)} cells, found {len(fields)}")
        item = dict(zip(header, fields))
        rows += 1
        if monetary:
            currency = item["currency"].strip().upper()
            if not re.fullmatch(r"[A-Z]{3}", currency):
                raise ValueError(f"Row {line}: currency must be a three-letter code")
            currencies.add(currency)
            unit = item.get("money_unit", "major").strip().lower()
            money_units.add(unit)
        for name in present:
            values[name].append(parse_number(item[name], name, line))
    if not rows:
        raise ValueError("CSV contains no data rows")
    if len(currencies) > 1:
        raise ValueError("Conflicting currencies; analyze each currency separately")
    if len(money_units) > 1:
        raise ValueError("Conflicting money units; normalize all values to major units first")
    if money_units and money_units != {"major"}:
        raise ValueError("Only money_unit=major is supported; convert minor units first")

    totals = {}
    unavailable = {}
    for name in METRICS:
        if name not in values:
            totals[name] = None
            unavailable[name] = "column absent"
        elif any(value is None for value in values[name]):
            totals[name] = None
            unavailable[name] = "one or more rows unknown"
        else:
            try:
                total = math.fsum(values[name])
            except OverflowError:
                raise ValueError(f"{name} total is outside supported numeric precision") from None
            if not math.isfinite(total):
                raise ValueError(f"{name} total is outside supported numeric precision")
            totals[name] = total

    ratios = {}
    ratio_unavailable = {}
    for label, (numerator, denominator) in RATIOS.items():
        n, d = totals[numerator], totals[denominator]
        if n is None or d is None:
            ratios[label] = None
            ratio_unavailable[label] = "numerator or denominator unknown"
        elif d == 0:
            ratios[label] = None
            ratio_unavailable[label] = "zero denominator"
        else:
            value = n / d
            if not math.isfinite(value):
                ratios[label] = None
                ratio_unavailable[label] = "outside supported numeric precision"
            else:
                ratios[label] = value

    return {
        "rows": rows,
        "currency": next(iter(currencies), None),
        "money_unit": "major" if monetary else None,
        "totals": totals,
        "unavailable_totals": unavailable,
        "ratios": ratios,
        "unavailable_ratios": ratio_unavailable,
        "notes": [
            "Ratios divide summed numerators by summed denominators; rate values are fractions, not percentages.",
            "Input rows must be nonoverlapping and have compatible definitions, windows, and attribution.",
            "Paid spend per new customer excludes other acquisition costs; revenue ROAS is not profit.",
            "Descriptive arithmetic only; no causal, statistical-significance, or account-health conclusion.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, help="Local user-provided CSV file")
    args = parser.parse_args()
    try:
        with args.csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
            result = analyze(stream)
    except (OSError, ValueError, csv.Error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
