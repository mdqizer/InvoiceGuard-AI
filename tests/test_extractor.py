import unittest
from core.extractor import extract_invoice_fields


class TestInvoiceExtractor(unittest.TestCase):

    def test_extract_invoice_details(self):

        sample_invoice = """
        INVOICE
        Vendor: ABC Technologies
        Invoice Number: INV-2026-001
        Invoice Date: 15/12/2026
        Due Date: 30/12/2026
        Grand Total: Rs. 12500.00
        """

        result = extract_invoice_fields(sample_invoice)

        self.assertEqual(result["invoice_number"], "INV-2026-001")
        self.assertEqual(result["invoice_date"], "15/12/2026")
        self.assertEqual(result["due_date"], "30/12/2026")
        self.assertEqual(result["total"], "12500.00")

    def test_missing_invoice_number(self):

        sample_invoice = """
        Vendor: ABC Technologies
        Grand Total: Rs. 5000
        """

        result = extract_invoice_fields(sample_invoice)

        self.assertIsNone(result["invoice_number"])


if __name__ == "__main__":
    unittest.main()