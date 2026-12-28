import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import core.database as database


class TestInvoiceDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db = Path(self.temp_dir.name) / "test_invoices.db"

        self.patcher = patch.object(
            database, "DATABASE_PATH", self.test_db
        )
        self.patcher.start()

        database.create_database()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_save_invoice(self):
        invoice = {
            "vendor": "ABC Technologies",
            "invoice_number": "INV-TEST-001",
            "invoice_date": "15/12/2026",
            "due_date": "30/12/2026",
            "total": "1180",
            "currency": "INR"
        }

        invoice_id = database.save_invoice(invoice)

        self.assertGreater(invoice_id, 0)

    def test_retrieve_invoice(self):
        invoice = {
            "vendor": "XYZ Suppliers",
            "invoice_number": "INV-TEST-002",
            "total": "2500"
        }

        database.save_invoice(invoice)

        records = database.get_all_invoices()

        self.assertTrue(
            any(
                record["invoice_number"] == "INV-TEST-002"
                for record in records
            )
        )


if __name__ == "__main__":
    unittest.main()