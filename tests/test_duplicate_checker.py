import unittest

from core.duplicate_checker import check_duplicate


class TestDuplicateChecker(unittest.TestCase):

    def setUp(self):
        self.existing_invoices = [
            {
                "vendor": "ABC Technologies",
                "invoice_number": "INV-001",
                "total": "1180"
            }
        ]

    def test_exact_duplicate(self):
        new_invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-001",
            "total": "1180"
        }

        result = check_duplicate(new_invoice, self.existing_invoices)

        self.assertEqual(
            result["duplicate_status"],
            "POTENTIAL DUPLICATE"
        )

    def test_similar_invoice(self):
        new_invoice = {
            "vendor": "ABC Technology",
            "invoice_number": "INV-002",
            "total": "1180"
        }

        result = check_duplicate(new_invoice, self.existing_invoices)

        self.assertEqual(
            result["duplicate_status"],
            "SIMILAR INVOICE - HUMAN REVIEW"
        )

    def test_no_duplicate(self):
        new_invoice = {
            "vendor": "XYZ Suppliers",
            "invoice_number": "INV-999",
            "total": "5000"
        }

        result = check_duplicate(new_invoice, self.existing_invoices)

        self.assertEqual(
            result["duplicate_status"],
            "NO MATCH FOUND"
        )


if __name__ == "__main__":
    unittest.main()