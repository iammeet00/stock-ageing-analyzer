# Stock Ageing Analyzer

A small, dependency-free Python tool that shows how much money is locked in
slow-moving stock. Built from real inventory-floor experience: dead stock
rarely announces itself, it just sits in the system until month-end.

## What it does

- Reads a CSV export of SKUs (from SAP, Excel, or any store system)
- Groups stock into ageing buckets: 0-30, 31-60, 61-90, 90+ days
- Shows SKU count, stock value, and value share per bucket
- Lists dead stock (90+ days by default) sorted by value, so the biggest
  money blockers come first

## Usage

```bash
python3 stock_ageing.py examples/sample_stock.csv
python3 stock_ageing.py your_stock.csv --dead-days 60
python3 stock_ageing.py your_stock.csv --today 2026-12-23
```

## Input format

```csv
sku,qty,unit_cost,last_movement_date
SKU-1001,120,450,2026-12-20
SKU-1004,300,199,2026-06-18
```

## Example output

```text
Stock ageing report as of 2026-12-23
Total SKUs: 6  Total stock value: 378,465.00

0-30 days    SKUs:    2  Value:   177,750.00  (47.0%)
31-60 days   SKUs:    1  Value:    53,940.00  (14.3%)
61-90 days   SKUs:    1  Value:    37,475.00  (9.9%)
90+ days     SKUs:    2  Value:   109,300.00  (28.9%)

Dead stock (90+ days, 2 SKUs, value 109,300.00):
  SKU-1004  qty 300  value 59,700.00  age 188 days
  SKU-1006  qty 80  value 49,600.00  age 120 days
```

## Tests

```bash
python3 -m unittest discover tests
```

## Why

Small retail chains often find dead stock only during audits. A weekly
ageing report makes slow movers visible early, while they can still be
transferred, discounted, or returned instead of written off.

## License

MIT

## Action list (new)

Every dead-stock line now carries a suggested action by age:
61+ days watch/push display, 90+ discount or transfer to a faster
store, 180+ clear or return to vendor. Export it for the store team:

    python3 stock_ageing.py examples/sample_stock.csv --csv-out action.csv
