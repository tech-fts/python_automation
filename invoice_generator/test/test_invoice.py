import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import invoice


class InvoiceTests(unittest.TestCase):
    def test_invoice_number(self):
        self.assertRegex(invoice.generate_inv_number(), r"^INV-\d{8}-\d{5}$")

    def test_missing_csv_and_blocked_data_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(invoice.file_check(root), [])
            (root / "data").touch()
            self.assertEqual(invoice.file_check(invoice.checking_folder(root)), [])

    def test_validation_rejects_bad_orders(self):
        valid = {"Customer": "A", "Product": "Cable", "Quantity": "3", "Unit Price": "0.10"}
        bad = [{}, *[
            dict(valid, **{field: value})
            for field, value in [
                ("Customer", " "), ("Product", None), ("Quantity", ""),
                ("Quantity", "-1"), ("Quantity", "1.5"), ("Unit Price", "bad"),
                ("Unit Price", "NaN"), ("Unit Price", "Infinity"), ("Unit Price", "-1"),
            ]
        ]]
        self.assertEqual(invoice.validate_order([valid, *bad]), [valid])

    def test_sample_csv_and_exact_money(self):
        rows = invoice.read_csv_files([Path(__file__).parent / "data" / "order.csv"])
        self.assertEqual(len(invoice.validate_order(rows)), len(rows))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            invoice.calculate_subtotal({"A": [{"Product": "Cable", "Quantity": "3", "Unit Price": "0.10"}]})
        self.assertIn("is 0.30", output.getvalue())

    def test_customer_totals_and_discount_threshold(self):
        grouped = {
            "A": [{"Product": "Cable", "Quantity": "3", "Unit Price": "0.10", "Total": "999"}],
            "B": [{"Product": "Monitor", "Quantity": "2", "Unit Price": "300.00"}],
        }
        self.assertIs(invoice.calculate_subtotal(grouped), grouped)
        invoice.calculate_total(grouped)
        self.assertEqual(grouped["A"][-1]["SubTotal"], invoice.Decimal("0.30"))
        self.assertEqual(grouped["A"][-1]["Discount"], invoice.Decimal("0.02"))
        self.assertEqual(grouped["A"][-1]["final_amount"], invoice.Decimal("0.28"))
        self.assertEqual(grouped["B"][-1]["final_amount"], invoice.Decimal("540.00"))
        self.assertEqual(invoice.calculate_dis(invoice.Decimal("500")), invoice.Decimal("0.05"))
        invoice.calculate_subtotal(grouped)
        invoice.calculate_total(grouped)
        self.assertEqual(grouped["A"][-1]["final_amount"], invoice.Decimal("0.28"))

    def test_empty_totals(self):
        self.assertEqual(invoice.calculate_subtotal({}), {})
        self.assertEqual(invoice.calculate_total({}), invoice.Decimal("0.00"))
        self.assertEqual(invoice.calculate_subtotal({"A": []}), {"A": []})
        self.assertEqual(invoice.calculate_total({"A": []}), invoice.Decimal("0.00"))

    def test_create_invoice_matches_example(self):
        orders = [
            {"Product": "Keyboard", "Quantity": "2", "Unit Price": "25.00", "Date": "2026-12-21"},
            {"Product": "Mouse", "Quantity": "3", "Unit Price": "10.00"},
        ]
        invoice.calculate_subtotal({"Customer A": orders})
        content = invoice.create_invoice("Customer A", orders, "INV-001", discount_rate=0)
        self.assertEqual(content, "\n".join([
            "================================",
            "            INVOICE",
            "================================",
            "Invoice No: INV-001",
            "Date: 2026-12-21",
            "Customer: Customer A",
            "--------------------------------",
            "Keyboard     2 x 25.00     50.00",
            "Mouse        3 x 10.00     30.00",
            "--------------------------------",
            "Subtotal                   80.00",
            "Discount                    0.00",
            "Total                      80.00",
            "================================",
            "",
        ]))
        self.assertEqual(orders[0]["Total"], invoice.Decimal("50.00"))

    def test_invoice_default_discount_and_metadata(self):
        orders = [{"Product": "Monitor", "Quantity": "2", "Unit Price": "300.00"}]
        invoice.calculate_subtotal({"A": orders})
        content = invoice.create_invoice("A", orders, invoice_date="2026-12-27")
        self.assertRegex(content, r"Invoice No: INV-\d{8}-\d{5}")
        self.assertIn("Date: 2026-12-27", content)
        self.assertRegex(content, r"Discount\s+60\.00\n")
        self.assertRegex(content, r"\nTotal\s+540\.00\n")
        with self.assertRaises(ValueError):
            invoice.create_invoice("A", [])
        for rate in ("-0.1", "1.1", "NaN", "Infinity"):
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                invoice.create_invoice("A", orders, discount_rate=rate)

    def test_save_invoice_and_preserve_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "invoices"
            path = invoice.save_invoice("Customer: မောင်\n", "INV-001", output)
            self.assertEqual(path, output / "INV-001.txt")
            self.assertEqual(path.read_text(encoding="utf-8"), "Customer: မောင်\n")
            with self.assertRaises(FileExistsError):
                invoice.save_invoice("replacement", "INV-001", output)
            self.assertEqual(path.read_text(encoding="utf-8"), "Customer: မောင်\n")
            with self.assertRaises(ValueError):
                invoice.save_invoice("invoice", "../outside", output)

    def test_main_saves_one_invoice_per_customer(self):
        sample = (Path(__file__).parent / "data" / "order.csv").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "data" / "orders.csv").write_text(sample, encoding="utf-8")
            with patch("invoice.Path.cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()):
                invoice.main()
            files = list((root / "invoices").glob("*.txt"))
            self.assertEqual(len(files), 5)
            contents = [path.read_text(encoding="utf-8") for path in files]
            for customer in ("A", "B", "C", "D", "E"):
                matching = [text for text in contents if f"Customer: Customer {customer}\n" in text]
                self.assertEqual(len(matching), 1)
            customer_a = next(text for text in contents if "Customer: Customer A\n" in text)
            self.assertIn("Date: 2026-12-21", customer_a)
            self.assertRegex(customer_a, r"Subtotal\s+75\.00\nDiscount\s+3\.75\nTotal\s+71\.25\n")
            for path in files:
                self.assertIn(f"Invoice No: {path.stem}\n", path.read_text(encoding="utf-8"))

    def test_main_without_valid_orders(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch("invoice.Path.cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()):
                invoice.main()
                (root / "data" / "bad.csv").write_text("Customer,Product,Quantity,Unit Price\nA,Cable,bad,1\n")
                invoice.main()
            self.assertFalse((root / "invoices").exists())


if __name__ == "__main__":
    unittest.main()
