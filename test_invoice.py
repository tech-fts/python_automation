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


if __name__ == "__main__":
    unittest.main()
