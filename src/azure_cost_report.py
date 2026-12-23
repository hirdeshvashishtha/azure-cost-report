"""Summarize Azure Cost Management CSV exports without network access."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation


def summarize(stream, group):
    reader = csv.DictReader(stream)
    fields = reader.fieldnames or []
    cost = next((x for x in ("CostInBillingCurrency", "PreTaxCost", "Cost") if x in fields), None)
    currency = next((x for x in ("BillingCurrency", "Currency") if x in fields), None)
    if not cost or not currency or group not in fields:
        raise ValueError("CSV needs a cost column, currency column and the selected group column")
    totals = defaultdict(Decimal)
    for line, row in enumerate(reader, 2):
        try:
            amount = Decimal(row[cost])
            if not amount.is_finite():
                raise ValueError()
            unit = (row[currency] or "").strip()
            if not unit:
                raise ValueError()
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(f"Invalid cost or currency on line {line}") from None
        label = (row[group] or "").strip() or "(unassigned)"
        totals[(unit, label)] += amount
    return [{"currency": unit, "group": label, "cost": str(amount)}
            for (unit, label), amount in sorted(totals.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Azure cost export CSV")
    parser.add_argument("--group", default="ServiceName", help="CSV column to group by")
    parser.add_argument("--budget", type=Decimal, help="Budget for one currency")
    parser.add_argument("--currency", help="Currency for the budget, e.g. USD")
    args = parser.parse_args()
    if (args.budget is None) != (args.currency is None):
        parser.error("--budget and --currency must be supplied together")
    if args.budget is not None and (not args.budget.is_finite() or args.budget < 0):
        parser.error("budget must be a non-negative finite number")
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            rows = summarize(stream, args.group)
        totals = defaultdict(Decimal)
        for row in rows:
            totals[row["currency"]] += Decimal(row["cost"])
        report = {"groups": rows, "totals": {k: str(v) for k, v in sorted(totals.items())}}
        if args.currency:
            if args.currency not in totals:
                raise ValueError("Budget currency does not appear in the export")
            report["over_budget"] = totals[args.currency] > args.budget
        print(json.dumps(report, indent=2))
        return 2 if report.get("over_budget") else 0
    except (OSError, ValueError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
