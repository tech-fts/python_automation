# My System

Small Python scripts for reading CSV orders, displaying line-item subtotals by customer, and backing up files.

## Requirements

- Python 3
- No third-party packages; both scripts use the Python standard library.

Run the commands below from the project directory. Both scripts use the current working directory to locate their input and output folders.

## Process orders

```bash
python3 invoice.py
```

The script reads nonempty `*.csv` files directly inside `data/`, validates their rows, groups valid orders by customer, and prints each product's subtotal using decimal arithmetic. A sample file is included at `data/order.csv`.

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

Output is printed to the terminal; the script does not save invoices or calculate a combined customer total. The `generate_inv_number()` helper returns an identifier such as `INV-20261226-12345`, but is not called by the main workflow and does not guarantee uniqueness.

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

Tests cover invoice-number format, invalid orders, missing CSV files, sample data, decimal calculations, backup copying and repeat runs, invalid backup destinations, and importing the backup module without creating files.

## Project files

| Path | Purpose |
| --- | --- |
| `invoice.py` | CSV order validation and subtotal display |
| `backup.py` | Top-level file backup utility |
| `data/order.csv` | Sample orders |
| `test_invoice.py` | Invoice regression tests |
| `test_backup.py` | Backup regression tests |

Generated backups, Python bytecode, and Windows download metadata are excluded from Git by `.gitignore`.
