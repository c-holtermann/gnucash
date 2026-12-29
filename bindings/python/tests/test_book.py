from unittest import TestCase, main

from gnucash import Session

class BookSession(TestCase):
    def setUp(self):
        self.ses = Session()
        self.book = self.ses.get_book()
        self.table = self.book.get_table()
        self.currency = self.table.lookup('CURRENCY', 'EUR')

class TestBook(BookSession):
    def test_dynamic_method_metadata(self):
        from inspect import signature
        from gnucash.function_class import doxygen_to_python_docstring
        from gnucash.gnucash_core import GncCommodityTable, GncPriceDB

        book_class = type(self.book)
        self.assertIn("Set the root account of this book.",
                      book_class.set_root_account.__doc__)
        self.assertIn("Return the root account of this book.",
                      book_class.get_root_account.__doc__)
        self.assertIn("Return the book's commodity table (GncCommodityTable).",
                      book_class.get_table.__doc__)
        self.assertIn("Return the book's price database (GncPriceDB).",
                      book_class.get_price_db.__doc__)
        for name in ("set_root_account", "get_root_account", "get_table", "get_price_db"):
            with self.subTest(method=name):
                method = getattr(book_class, name)
                declared = getattr(book_class, f"_declared_method_{name}")
                self.assertEqual(signature(method), signature(declared))
                self.assertNotEqual(method._generated_signature, signature(method))
                self.assertIn(doxygen_to_python_docstring(method._generated_docstring),
                              method.__doc__)
                self.assertIn("Automatically generated wrapper documentation for",
                              method.__doc__)
                self.assertEqual(method.__doc__.splitlines().count("-" * 72), 2)
        self.assertIn("@param account", book_class._declared_method_set_root_account.__doc__)
        self.assertIn("account: The root Account for this book.",
                      book_class.set_root_account.__doc__)
        self.assertNotIn("@param account", book_class.set_root_account.__doc__)
        self.assertEqual(str(signature(self.book.set_root_account)), "(account)")
        self.assertEqual(str(signature(self.book.get_table)), "()")
        self.assertIsInstance(self.book.get_table(), GncCommodityTable)
        self.assertIsInstance(self.book.get_price_db(), GncPriceDB)

    def test_markclosed(self):
        self.ses.end()

    def test_book_docstring_coverage(self):
        from inspect import signature
        from gnucash import Book
        from gnucash.function_class import doxygen_to_python_docstring

        expected = {
            "BillLookupByID", "BillNextID", "CustomerLookup", "CustomerLookupByID",
            "CustomerNextID", "EmployeeLookup", "EntryLookup", "InvoiceLookup",
            "InvoiceLookupByID", "InvoiceNextID", "JobLookup", "TaxTableGetTables",
            "TaxTableLookup", "TaxTableLookupByName", "VendorLookup",
            "VendorLookupByID", "VendorNextID", "get_autoreadonly_gdate",
            "get_backend", "get_default_invoice_report_guid",
            "get_default_invoice_report_name", "get_default_invoice_report_timeout",
            "get_num_days_autoreadonly", "get_price_db", "get_root_account",
            "get_table", "increment_and_format_counter", "new",
            "reset_num_days_autoreadonly_cache", "session_not_saved", "set_backend",
            "set_default_invoice_report", "set_root_account", "shutting_down",
            "use_split_action_for_num_field", "use_trading_accounts", "uses_autoreadonly",
        }
        public_methods = {name: method for name, method in vars(Book).items()
                          if not name.startswith("_") and callable(method)}
        self.assertTrue(expected.issubset(public_methods), expected - public_methods.keys())
        self.assertEqual(Book.__doc__, doxygen_to_python_docstring(Book._doxygen_docstring))
        self.assertIn("Book(instance=existing_book)", Book.__doc__)

        for name, method in public_methods.items():
            with self.subTest(method=name):
                declaration = getattr(Book, f"_declared_method_{name}", None)
                if declaration is not None:
                    self.assertTrue(declaration.__doc__.lstrip().startswith("!"))
                    declared_doc = doxygen_to_python_docstring(declaration.__doc__)
                    self.assertTrue(method.__doc__.startswith(declared_doc))
                    self.assertEqual(method.__doc__.splitlines().count("-" * 72), 2)
                    self.assertEqual(signature(method), signature(declaration))
                else:
                    self.assertTrue(hasattr(method, "_doxygen_docstring"),
                                    f"Missing explicit documentation: Book.{name}")
                    self.assertTrue(method._doxygen_docstring.lstrip().startswith("!"))
                    self.assertEqual(method.__doc__,
                                     doxygen_to_python_docstring(method._doxygen_docstring))

    def test_native_book_method_signatures(self):
        from inspect import signature
        from gnucash import Book

        self.assertEqual(str(signature(Book.get_backend)), "(self)")
        self.assertEqual(str(signature(Book.set_backend)), "(self, backend)")
        self.assertEqual(str(signature(Book.set_default_invoice_report)), "(self, guid, name)")
        self.assertEqual(str(signature(Book.increment_and_format_counter)), "(self, counter_name)")
        self.assertIn("AttributeError", Book.increment_and_format_counter.__doc__)
        # Do not advertise a new signature or call the unusable prefix-imported
        # constructor as an instance method. Its original behavior is unchanged.
        self.assertEqual(signature(Book.new), Book.new._generated_signature)
        self.assertIn("Use Book() instead.", Book.new.__doc__)


if __name__ == '__main__':
    main()
