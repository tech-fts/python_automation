import contextlib
import io
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
