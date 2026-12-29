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

if __name__ == '__main__':
    main()
