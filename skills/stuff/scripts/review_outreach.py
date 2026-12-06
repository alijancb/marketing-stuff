#!/usr/bin/env python3
"""Review a local outreach snapshot without network access or changing files.

Usage: python3 review_outreach.py results.csv --as-of 2026-12-06 --window-days 7

Required CSV columns (order is flexible): organization_id, experiment_id, segment,
message_version, first_sent_at, delivery, reply, outcome. One row per organization
per experiment; use the same stable organization_id across experiments. IDs are
case-insensitive. first_sent_at is YYYY-MM-DD. All rows describe the supplied
snapshot as of --as-of, not a message/event log. Consolidate follow-ups first.

delivery: delivered | bounced | unknown
reply: no_reply | positive | negative | other | opt_out | unknown
outcome: none | qualified_conversation | trial | customer | unknown
Blank statuses mean unknown, not zero. Outcomes are mutually exclusive latest
recorded states, not a cumulative funnel; a trial does not imply qualification.
Use consistent definitions within a comparison. The helper cannot verify these
labels, dates, delivery, attribution, or whether records cover every prospect.

--window-days is the user's observation window, not a recommended follow-up
cadence. Counts are descriptive snapshots; results observed for different lengths
of time are not a controlled experiment. No automatic winner or send queue.
"""

import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys


COLUMNS = (
    "organization_id", "experiment_id", "segment", "message_version",
    "first_sent_at", "delivery", "reply", "outcome",
)
STATUSES = {
    "delivery": ("delivered", "bounced", "unknown"),
    "reply": ("no_reply", "positive", "negative", "other", "opt_out", "unknown"),
    "outcome": ("none", "qualified_conversation", "trial", "customer", "unknown"),
}
REPLIED = {"positive", "negative", "other", "opt_out"}


def parse_date(value, label):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"{label} must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{label} is not a valid calendar date") from None


def fraction(rows, field, values):
    """Only confirmed delivery belongs to the denominator; unknowns stay visible."""
    delivered = [row for row in rows if row["delivery"] == "delivered"]
    numerator = sum(row[field] in values for row in delivered)
    unknown = sum(row[field] == "unknown" for row in delivered)
    reason = "unknown statuses among delivered organizations" if unknown else (
        "zero confirmed delivered organizations" if not delivered else None
    )
    return {
        "numerator": numerator,
        "denominator": len(delivered),
        "unknown_in_denominator": unknown,
        "value": None if reason else numerator / len(delivered),
        "unavailable_reason": reason,
    }


def summarize(rows):
    counts = {
        field: {status: sum(row[field] == status for row in rows) for status in statuses}
        for field, statuses in STATUSES.items()
    }
    return {
        "organizations": len(rows),
        "counts": counts,
        "observed_replies": sum(row["reply"] in REPLIED for row in rows),
        "mature_observations": sum(row["mature"] for row in rows),
        "immature_observations": sum(not row["mature"] for row in rows),
        "mature_delivered_no_reply": sum(
            row["mature"] and row["delivery"] == "delivered" and row["reply"] == "no_reply"
            for row in rows
        ),
        "pending_delivered_no_reply": sum(
            not row["mature"] and row["delivery"] == "delivered" and row["reply"] == "no_reply"
            for row in rows
        ),
        "fractions_among_confirmed_delivered": {
            "replies": fraction(rows, "reply", REPLIED),
            "positive_replies": fraction(rows, "reply", {"positive"}),
            "qualified_conversation_state": fraction(rows, "outcome", {"qualified_conversation"}),
            "trial_state": fraction(rows, "outcome", {"trial"}),
            "customer_state": fraction(rows, "outcome", {"customer"}),
        },
    }


def review(stream, as_of, window_days):
    snapshot_date = parse_date(as_of, "as_of")
    if isinstance(window_days, bool) or not isinstance(window_days, int) or window_days < 1:
        raise ValueError("window_days must be a positive integer chosen for this experiment")
    reader = csv.reader(stream, strict=True)
    try:
        header = [name.strip().lstrip("\ufeff") for name in next(reader)]
    except StopIteration:
        raise ValueError("CSV is empty") from None
    if len(header) != len(set(header)) or set(header) != set(COLUMNS):
        raise ValueError("CSV must contain each required column exactly once: " + ", ".join(COLUMNS))

    groups, seen, organizations = {}, set(), set()
    stopped, holds = {}, []
    for fields in reader:
        if not fields:
            continue
        line = reader.line_num
        if len(fields) != len(header):
            raise ValueError(f"Row {line}: expected {len(header)} cells, found {len(fields)}")
        row = {key: value.strip() for key, value in zip(header, fields)}
        for key in COLUMNS[:4]:
            if not row[key]:
                raise ValueError(f"Row {line}: {key} must be nonempty")
        for key in ("organization_id", "experiment_id"):
            row[key] = row[key].casefold()
        identity = (row["experiment_id"], row["organization_id"])
        if identity in seen:
            raise ValueError(f"Row {line}: duplicate organization within experiment; consolidate its history first")
        seen.add(identity)
        organizations.add(row["organization_id"])
        sent = parse_date(row["first_sent_at"], f"Row {line}: first_sent_at")
        if sent > snapshot_date:
            raise ValueError(f"Row {line}: first_sent_at is after as_of")
        row["mature"] = (snapshot_date - sent).days >= window_days
        for key, allowed in STATUSES.items():
            row[key] = row[key].lower() or "unknown"
            if row[key] not in allowed:
                raise ValueError(f"Row {line}: unsupported {key} {row[key]!r}")
        if row["delivery"] == "bounced" and (
            row["reply"] in REPLIED or row["outcome"] not in {"none", "unknown"}
        ):
            raise ValueError(f"Row {line}: bounced delivery contradicts reply or attributed outcome")

        group_key = (row["experiment_id"], row["segment"], row["message_version"])
        groups.setdefault(group_key, []).append(row)
        stop_reasons = []
        if row["delivery"] == "bounced":
            stop_reasons.append("bounced")
        if row["reply"] in REPLIED:
            stop_reasons.append("opt_out" if row["reply"] == "opt_out" else "reply_received")
        if row["outcome"] not in {"none", "unknown"}:
            stop_reasons.append("outcome_recorded")
        if stop_reasons:
            stopped.setdefault(row["organization_id"], set()).update(stop_reasons)
        reasons = [f"{key}_unknown" for key in STATUSES if row[key] == "unknown"]
        if not row["mature"]:
            reasons.append("observation_window_incomplete")
        if reasons:
            holds.append({"organization_id": row["organization_id"],
                          "experiment_id": row["experiment_id"], "reasons": reasons})

    if not seen:
        raise ValueError("CSV contains no data rows")
    return {
        "as_of": as_of,
        "window_days": window_days,
        "organization_experiment_records": len(seen),
        "unique_organizations": len(organizations),
        "groups": [
            {"experiment_id": key[0], "segment": key[1], "message_version": key[2], **summarize(groups[key])}
            for key in sorted(groups)
        ],
        "stop_cold_followups": [
            {"organization_id": organization, "reasons": sorted(reasons)}
            for organization, reasons in sorted(stopped.items())
        ],
        "review_holds": sorted(holds, key=lambda item: (item["experiment_id"], item["organization_id"])),
        "notes": [
            "Statuses are supplied observations, not verified events or causal attribution.",
            "Fractions are 0–1 values among confirmed delivered organizations; unknown delivery is excluded and counted separately.",
            "Unknown reply/outcome statuses make the corresponding fraction unavailable; known counts remain partial observations.",
            "Outcomes are exclusive latest states, not cumulative funnel stages. Counts across experiments can include the same organization.",
            "Maturity uses first_sent_at, not time since the last follow-up. Snapshot coverage must be supplied; observation lengths can still differ. No significance, winner, or forecast is inferred.",
            "Any reply, bounce, or recorded outcome stops the cold sequence for that organization across this supplied snapshot. Handle replies manually; honor opt-outs.",
            "This is not an authorized sending queue. Absence from stop/hold lists does not authorize another message or establish appropriate timing.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--as-of", required=True, help="Snapshot date in YYYY-MM-DD")
    parser.add_argument("--window-days", required=True, type=int, help="User-chosen minimum observation window")
    args = parser.parse_args()
    try:
        with args.csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
            result = review(stream, args.as_of, args.window_days)
    except (OSError, ValueError, csv.Error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
