from unittest import TestCase, main

from gnucash import Session

class BookSession(TestCase):
    def setUp(self):
        self.ses = Session()
        self.book = self.ses.get_book()
        self.table = self.book.get_table()
        self.currency = self.table.lookup('CURRENCY', 'EUR')

class TestBook(BookSession):
    def test_dynamic_method_docstrings(self):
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
        self.assertIsInstance(self.book.get_table(), GncCommodityTable)
        self.assertIsInstance(self.book.get_price_db(), GncPriceDB)

    def test_markclosed(self):
        self.ses.end()

if __name__ == '__main__':
    main()
