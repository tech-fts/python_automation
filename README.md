# My System

Small Python scripts for creating text invoices from CSV orders and backing up files.

## Requirements

- Python 3
- No third-party packages; both scripts use the Python standard library.

Run the commands below from the project directory. Both scripts use the current working directory to locate their input and output folders.

## Process orders

```bash
python3 invoice.py
```

The script reads nonempty `*.csv` files directly inside `data/`, validates their rows, groups valid orders by customer, and calculates each product's subtotal using decimal arithmetic. It prints an invoice for each customer and saves it as `invoices/<invoice-number>.txt`. A sample file is included at `data/order.csv`.

Use UTF-8 CSV files with a header row. The sample format is:

```csv
Order ID,Date,Customer,Product,Quantity,Unit Price,Total
ORD-001,2026-12-21,Customer A,Keyboard,2,25.00,50.00
```

The fields used for validation and calculations are:

| Field | Requirement |
| --- | --- |
| `Customer` | Nonblank name |
| `Product` | Nonblank product name |
| `Quantity` | Positive integer |
| `Unit Price` | Finite, nonnegative decimal number |

Invalid rows are skipped. Subtotals are calculated from `Quantity` and `Unit Price`; the supplied `Total` is not checked or used. If `data/` is missing, it is created. Missing CSV files and empty files are reported without processing orders.

Each invoice includes an invoice number, date, customer, product quantities and prices, line totals, subtotal, discount amount, and final total. The date comes from the customer's first order, falling back to today's date when missing. Multiple order dates are combined into one invoice per customer.

The discount is 5% for subtotals up to and including 500, and 10% above 500. Line totals and discount amounts are rounded to two decimal places using half-up rounding. For example, a subtotal of 80.00 receives a discount of 4.00 and a final total of 76.00.

The existing read → validate → group → subtotal → total steps in `main()` run before invoice generation and saving. The helpers can also be called directly:

```python
from invoice import create_invoice, save_invoice

orders = [
    {"Product": "Keyboard", "Quantity": "2", "Unit Price": "25.00", "Date": "2026-12-21"},
    {"Product": "Mouse", "Quantity": "3", "Unit Price": "10.00"},
]
content = create_invoice("Customer A", orders, "INV-001", discount_rate=0)
path = save_invoice(content, "INV-001")
```

`create_invoice()` returns the formatted text. Omit `discount_rate` to use the standard discount rules, or pass `0` for no discount. `save_invoice()` creates the output directory, writes UTF-8 text, and returns the saved path. It raises `FileExistsError` if that invoice filename already exists.

The `generate_inv_number()` helper returns an identifier such as `INV-20261226-12345`. Its random suffix does not guarantee uniqueness; if saving reports a collision, rerun to generate a new number. Each successful run creates new invoice files rather than replacing earlier ones. No invoice files are created when there are no valid orders.

## Back up files

```bash
python3 backup.py
```

The script creates `backup/` in the current working directory and copies its top-level files into it, preserving file metadata where supported. Original files remain in place. Running it again overwrites matching filenames in `backup/`.

Subdirectories are skipped, including `data/`, so this command does not back up the order CSV files. If a regular file already occupies the `backup` path, the script raises `NotADirectoryError`.

## Run tests

```bash
python3 -m unittest discover -v
```

Tests cover invoice formatting and saving, the complete CSV-to-invoice workflow, empty input, discount calculations, invoice-number format, invalid orders, decimal calculations, backup copying and repeat runs, invalid backup destinations, and importing the backup module without creating files.

## Project files

| Path | Purpose |
| --- | --- |
| `invoice.py` | CSV order validation, calculations, invoice generation and saving |
| `backup.py` | Top-level file backup utility |
| `data/order.csv` | Sample orders |
| `test_invoice.py` | Invoice regression tests |
| `test_backup.py` | Backup regression tests |

Generated invoices, backups, Python bytecode, and Windows download metadata are excluded from Git by `.gitignore`.
