#!/usr/bin/env python3
"""Stock ageing analyzer for small retail and warehouse teams.

Reads a CSV of SKUs with quantity, unit cost and last movement date,
then reports ageing buckets and the value locked in slow-moving stock.

CSV columns: sku,qty,unit_cost,last_movement_date (YYYY-MM-DD)
Only the Python standard library is used.
"""

import argparse
import csv
import sys
from datetime import date, datetime

BUCKETS = [(0, 30, "0-30 days"), (31, 60, "31-60 days"),
           (61, 90, "61-90 days"), (91, None, "90+ days")]


def bucket_for(age_days):
    for low, high, label in BUCKETS:
        if age_days >= low and (high is None or age_days <= high):
            return label
    return "90+ days"


def parse_rows(rows, today):
    items = []
    for row in rows:
        qty = float(row["qty"])
        unit_cost = float(row["unit_cost"])
        moved = datetime.strptime(row["last_movement_date"].strip(), "%Y-%m-%d").date()
        age = (today - moved).days
        items.append({
            "sku": row["sku"].strip(),
            "qty": qty,
            "value": qty * unit_cost,
            "age_days": age,
            "bucket": bucket_for(age),
        })
    return items


def summarise(items):
    summary = {label: {"skus": 0, "value": 0.0} for _, _, label in BUCKETS}
    for item in items:
        entry = summary[item["bucket"]]
        entry["skus"] += 1
        entry["value"] += item["value"]
    return summary


def action_for(age_days):
    """Suggested action by age: transfer, discount, or clear."""
    if age_days >= 180:
        return "Clear / return to vendor"
    if age_days >= 90:
        return "Discount or transfer to a faster store"
    if age_days >= 61:
        return "Watch: push display / bundle offer"
    return "Healthy"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Analyse stock ageing from a CSV file.")
    parser.add_argument("csv_file", help="CSV with sku,qty,unit_cost,last_movement_date")
    parser.add_argument("--today", help="Reference date YYYY-MM-DD (default: today)")
    parser.add_argument("--dead-days", type=int, default=90,
                        help="Days without movement to flag as dead stock (default 90)")
    parser.add_argument("--csv-out", help="Write the dead-stock action list to this CSV file")
    args = parser.parse_args(argv)

    today = (datetime.strptime(args.today, "%Y-%m-%d").date()
             if args.today else date.today())

    with open(args.csv_file, newline="", encoding="utf-8") as handle:
        items = parse_rows(csv.DictReader(handle), today)

    summary = summarise(items)
    total_value = sum(item["value"] for item in items)

    print(f"Stock ageing report as of {today.isoformat()}")
    print(f"Total SKUs: {len(items)}  Total stock value: {total_value:,.2f}")
    print()
    for _, _, label in BUCKETS:
        entry = summary[label]
        share = (entry["value"] / total_value * 100) if total_value else 0
        print(f"{label:12} SKUs: {entry['skus']:4}  Value: {entry['value']:12,.2f}  ({share:.1f}%)")

    dead = [i for i in items if i["age_days"] >= args.dead_days]
    print()
    print(f"Dead stock ({args.dead_days}+ days, {len(dead)} SKUs, "
          f"value {sum(i['value'] for i in dead):,.2f}):")
    for item in sorted(dead, key=lambda i: -i["value"]):
        print(f"  {item['sku']}  qty {item['qty']:g}  value {item['value']:,.2f}  "
              f"age {item['age_days']} days  action: {action_for(item['age_days'])}")

    if args.csv_out:
        with open(args.csv_out, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["sku", "qty", "value", "age_days", "action"])
            for item in sorted(dead, key=lambda i: -i["value"]):
                writer.writerow([item["sku"], f"{item['qty']:g}",
                                 f"{item['value']:.2f}", item["age_days"],
                                 action_for(item["age_days"])])
        print(f"\nAction list written to {args.csv_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
