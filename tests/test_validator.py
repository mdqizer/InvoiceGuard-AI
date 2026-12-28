import unittest

from core.validator import validate_invoice


class TestInvoiceValidator(unittest.TestCase):

    def test_valid_invoice(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-001",
            "invoice_date": "15/12/2026",
            "subtotal": "1000",
            "tax": "180",
            "total": "1180"
        }

        result = validate_invoice(invoice)

        self.assertEqual(
            result["status"],
            "READY FOR CLERK REVIEW"
        )
        self.assertEqual(result["issues"], [])

    def test_missing_invoice_number(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_date": "15/12/2026",
            "total": "5000"
        }

        result = validate_invoice(invoice)

        self.assertTrue(
            any(
                "invoice_number" in issue
                for issue in result["issues"]
            )
        )

    def test_invalid_invoice_total(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-003",
            "invoice_date": "15/12/2026",
            "total": "-500"
        }

        result = validate_invoice(invoice)

        self.assertTrue(
            any(
                "greater than zero" in issue
                for issue in result["issues"]
            )
        )

    def test_correct_line_item_calculation(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-004",
            "invoice_date": "15/12/2026",
            "line_items": [
                {
                    "quantity": "10",
                    "unit_price": "100",
                    "line_total": "1000"
                }
            ],
            "subtotal": "1000",
            "tax": "180",
            "total": "1180"
        }

        result = validate_invoice(invoice)

        self.assertEqual(result["issues"], [])

    def test_incorrect_line_item_calculation(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-005",
            "invoice_date": "15/12/2026",
            "line_items": [
                {
                    "quantity": "10",
                    "unit_price": "100",
                    "line_total": "950"
                }
            ],
            "subtotal": "950",
            "tax": "171",
            "total": "1121"
        }

        result = validate_invoice(invoice)

        self.assertTrue(
            any(
                "Quantity multiplied by" in issue
                for issue in result["issues"]
            )
        )

    def test_subtotal_mismatch(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-006",
            "invoice_date": "15/12/2026",
            "line_items": [
                {
                    "quantity": "10",
                    "unit_price": "100",
                    "line_total": "1000"
                }
            ],
            "subtotal": "900",
            "tax": "180",
            "total": "1080"
        }

        result = validate_invoice(invoice)

        self.assertTrue(
            any(
                "Subtotal does not match" in issue
                for issue in result["issues"]
            )
        )

    def test_grand_total_mismatch(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-007",
            "invoice_date": "15/12/2026",
            "subtotal": "1000",
            "tax": "180",
            "total": "1280"
        }

        result = validate_invoice(invoice)

        self.assertTrue(
            any(
                "Subtotal plus tax" in issue
                for issue in result["issues"]
            )
        )


if __name__ == "__main__":
    unittest.main()
