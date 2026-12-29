# gnucash_core.py -- High level python wrapper classes for the core parts
#                    of GnuCash
#
# Copyright (C) 2008 ParIT Worker Co-operative <paritinfo@parit.ca>
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License as
# published by the Free Software Foundation; either version 2 of
# the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, contact:
# Free Software Foundation           Voice:  +1-617-542-5942
# 51 Franklin Street, Fifth Floor    Fax:    +1-617-542-2652
# Boston, MA  02110-1301,  USA       gnu@gnu.org
#
# @author Mark Jenkins, ParIT Worker Co-operative <mark@parit.ca>
# @author Jeff Green,   ParIT Worker Co-operative <jeff@parit.ca>

# The following is for doxygen

## @defgroup python_bindings Python Bindings Module
#  Also have a look at the page @ref python_bindings_page.

## @defgroup python_bindings_examples Python Bindings Examples Module
#  @ingroup python_bindings
#  The python-bindings come with quite a lot of example scripts.

##  @page python_bindings_page Python bindings
#   Also have a look at group @ref python_bindings.
#
#   In the source tree they are located at bindings/python.
#
#   To enable them in the compilation process you have to add  -DWITH_PYTHON=ON
#   to the call of cmake.
#
#   As a starting point have a look at the \link python_bindings_examples example-scripts\endlink.
#
#   @section possibilities What can Python Bindings be used for ?
#
#   The python bindings supply the ability to access a wide range of the core functions of GnuCash. You
#   can read and write Transactions, Commodities, Lots, access the business stuff... You gain the ability
#   to manipulate your financial data with a flexible scripting language.
#
#   Not everything GnuCash can is possible to access though. The bindings focus on basic accounting functions.
#   Have a look at the examples to get an impression.
#
#   Some functions are broken because they have not been wrapped properly. They may crash the program or return unaccessible values.
#   Please file a bug report if you find one to help support the development process.
#
#   @section python_bindings_section Principles
#   The python-bindings are generated using SWIG from parts of the source-files of GnuCash.
#
#   @note Python-scripts should not be executed while GnuCash runs. GnuCash is designed as
#   a single user application with only one program accessing the data at one time. You can force your
#   access but that may corrupt data. Maybe one day that may change but for the moment there is no active development on that.
#
#   @subsection swigworks What SWIG does
#
#   SWIG extracts information from the c-sources and provides access to the structures
#   to python. It's work is controlled by interface files :
#
#   @li gnucash_core.i
#   @li timespec.i
#   @li glib.i
#   @li @link base-typemaps.i src/base-typemaps.i @endlink This file is shared with Guile.
#
#   it outputs:
#
#   @li gnucash_core.c
#   @li gnucash_core_c.py
#
#   If you have generated your own local doxygen documentation (by "make doc") after having compiled the python-bindings, doxygen
#   will include SWIGs output-files.
#   It's actually quite interesting to have a look at them through doxygen, because they contain all that you can
#   access from python.
#
#   This c-style-api is the bottom layer. It is a quite raw extract and close to the original source. Some more details are described further down.
#
#   For some parts there is a second layer of a nice pythonic interface. It is declared
#   in
#   @li gnucash_core.py and
#   @li gnucash_business.py.
#   @li function_class.py contains helper functions for that.
#
#   @section howto How to use the Python bindings
#   @subsection highlevel High level python wrapper classes
#   If you
#
#   @code >> import gnucash @endcode
#
#   You can access the structures of the high level api. For Example you get a Session object by
#
#   @code >> session=gnucash.Session() @endcode
#
#   Here you will find easy to use things. But sometimes - and at the current level rather sooner than
#   later - you may be forced to search for solutions at the :
#
#   @subsection c_style_api C-style-api
#
#   If you
#
#   @code >> import gnucash @endcode
#
#   The c-style-api can be accessed via gnucash.gnucash_core_c. You can have a look at all the possibilities
#   at gnucash_core_c.py.
#
#   You will find a lot of pointers here which you can just ignore if input and output of the function have the
#   same type.
#
#   For example you could start a session by gnucash.gnucash_core_c.qof_session_begin(). But if you just try
#
#   @code session=gnucash.gnucash_core_c.qof_session_begin() @endcode
#
#   you will get an error message and realize the lack of convenience for you have to add the correct function parameters.
#
#   Not all of the available structures will work. SWIG just takes everything from the sources that it is fed with and translates it. Not everything
#   is a working translation, because not everything has been worked through. At this point you are getting closer to the developers who you can
#   contact at the mailing-list gnucash-devel@gnucash.org. There may be a workaround. Maybe the problem can only be fixed by changing SWIGs input
#   files to correctly translate the c-source. Feel free to post a question at the developers list. It may awaken the interest of someone who creates
#   some more beautiful python-interfaces.
#
#   @section Thisorthat When to use which api ?
#
#   The start would surely be the high-level api for you can be quite sure to have something working and you will maybe find
#   explanations in the example-scripts. If you search for something that is not yet implemented in that way you will have to
#   take your way to the c-style-api.
#
#   @section pydoc (Further) documentation
#
#   @li The documentation you just read uses doxygen. It collects documentation in GnuCash's sources. Besides that there is
#   @li the classic python-documentation using help() and docstrings. Have a look at both.
#   @li There is a page in the GnuCash wiki at https://wiki.gnucash.org/wiki/Python
#   @li You may also have a look into the archives of gnucash-devel@gnucash.org.
#   @li On Bugzilla there is also some interesting talk regarding the development process.
#   @li Then you can use the abilities of git to see the history of the code by @code git log @endcode done in the directory of the python-bindings.
#
#   @section pytodo To-Do
#   @li Work out the relation of scheme/guile and python-bindings
#   @li maybe join python_bindings_page and group
#   @li work on the structure of the documentation to make it more clear
#   @li try to make SWIG include the documentation of the c-source
#   @li make function-links in SWIG-generated files work.
#   @li some words to the tests
#
# @author Christoph Holtermann
# @date December 2010


## @file
#  @brief High level python wrapper classes for the core parts of GnuCash
#  @author Mark Jenkins, ParIT Worker Co-operative <mark@parit.ca>
#  @author Jeff Green,   ParIT Worker Co-operative <jeff@parit.ca>
#  @ingroup python_bindings

import operator

from enum import IntEnum
from urllib.parse import urlparse

from gnucash import gnucash_core_c
from gnucash import _sw_core_utils

from gnucash.function_class import bind_gnucash_method, doxygen_docstring
from gnucash.function_class import \
     ClassFromFunctions, extract_attributes_with_prefix, \
     default_arguments_decorator, method_function_returns_instance, \
     methods_return_instance, process_list_convert_to_instance, \
     method_function_returns_instance_list, methods_return_instance_lists

from gnucash.gnucash_core_c import gncInvoiceLookup, gncInvoiceGetInvoiceFromTxn, \
    gncInvoiceGetInvoiceFromLot, gncEntryLookup, gncInvoiceLookup, \
    gncCustomerLookup, gncVendorLookup, gncJobLookup, gncEmployeeLookup, \
    gncTaxTableLookup, gncTaxTableLookupByName, gnc_search_invoice_on_id, \
    gnc_search_customer_on_id, gnc_search_bill_on_id , \
    gnc_search_vendor_on_id, gncInvoiceNextID, gncCustomerNextID, \
    gncVendorNextID, gncTaxTableGetTables, gnc_numeric_zero, \
    gnc_numeric_create, double_to_gnc_numeric, gnc_numeric_from_string, \
    gnc_numeric_to_string, gnc_numeric_check

from gnucash.deprecation import (
    deprecated_args_session,
    deprecated_args_session_init,
    deprecated_args_session_begin,
    deprecated
)

try:
    import gettext

    _localedir = _sw_core_utils.gnc_path_get_localedir()
    gettext.install(_sw_core_utils.GETTEXT_PACKAGE, _localedir)
except:
    print()
    print("Problem importing gettext!")
    import traceback
    import sys
    exc_type, exc_value, exc_traceback = sys.exc_info()
    traceback.print_exception(exc_type, exc_value, exc_traceback)
    print()

    def _(s):
        """Null translator function, gettext not available"""
        return s

    import builtins
    builtins.__dict__['_'] = _

class GnuCashCoreClass(ClassFromFunctions):
    _module = gnucash_core_c

    def do_lookup_create_oo_instance(self, lookup_function, cls, *args):
        thing = lookup_function(self.get_instance(), *args)
        if thing != None:
            thing = cls(instance=thing)
        return thing


class GnuCashBackendException(Exception):
    def __init__(self, msg, errors):
        Exception.__init__(self, msg)
        self.errors = errors


class SessionOpenMode(IntEnum):
    """Mode for opening sessions.

    This replaces three booleans that were passed in order: ignore_lock, create,
    and force. It's structured so that one can use it as a bit field with the
    values in the same order, i.e. ignore_lock = 1 << 2, create_new = 1 << 1, and
    force_new = 1.

    enumeration members
    -------------------

    SESSION_NORMAL_OPEN = 0     (All False)
    Open will fail if the URI doesn't exist or is locked.

    SESSION_NEW_STORE = 2       (False, True, False (create))
    Create a new store at the URI. It will fail if the store already exists and is found to contain data that would be overwritten.

    SESSION_NEW_OVERWRITE = 3   (False, True, True (create | force))
    Create a new store at the URI even if a store already exists there.

    SESSION_READ_ONLY = 4,      (True, False, False (ignore_lock))
    Open the session read-only, ignoring any existing lock and not creating one if the URI isn't locked.

    SESSION_BREAK_LOCK = 5     (True, False, True (ignore_lock | force))
    Open the session, taking over any existing lock.

    source: lignucash/engine/qofsession.h
    """

    SESSION_NORMAL_OPEN = gnucash_core_c.SESSION_NORMAL_OPEN
    """All False
    Open will fail if the URI doesn't exist or is locked."""

    SESSION_NEW_STORE = gnucash_core_c.SESSION_NEW_STORE
    """False, True, False (create)
    Create a new store at the URI. It will fail if the store already exists and is found to contain data that would be overwritten."""

    SESSION_NEW_OVERWRITE = gnucash_core_c.SESSION_NEW_OVERWRITE
    """False, True, True (create | force)
    Create a new store at the URI even if a store already exists there."""

    SESSION_READ_ONLY = gnucash_core_c.SESSION_READ_ONLY
    """True, False, False (ignore_lock)
    Open the session read-only, ignoring any existing lock and not creating one if the URI isn't locked."""

    SESSION_BREAK_LOCK = gnucash_core_c.SESSION_BREAK_LOCK
    """True, False, True (ignore_lock | force)
    Open the session, taking over any existing lock."""


class PriceSource(IntEnum):
    """Price source, mirroring the C PriceSource enum in gnc-pricedb.h.

    Pass a member to GncPrice.set_source().
    """

    EDIT_DLG          = gnucash_core_c.PRICE_SOURCE_EDIT_DLG
    FINANCE_QUOTE     = gnucash_core_c.PRICE_SOURCE_FQ
    USER_PRICE        = gnucash_core_c.PRICE_SOURCE_USER_PRICE
    XFER_DLG_VAL      = gnucash_core_c.PRICE_SOURCE_XFER_DLG_VAL
    SPLIT_REG         = gnucash_core_c.PRICE_SOURCE_SPLIT_REG
    SPLIT_IMPORT      = gnucash_core_c.PRICE_SOURCE_SPLIT_IMPORT
    STOCK_SPLIT       = gnucash_core_c.PRICE_SOURCE_STOCK_SPLIT
    STOCK_TRANSACTION = gnucash_core_c.PRICE_SOURCE_STOCK_TRANSACTION
    INVOICE           = gnucash_core_c.PRICE_SOURCE_INVOICE
    TEMP              = gnucash_core_c.PRICE_SOURCE_TEMP
    INVALID           = gnucash_core_c.PRICE_SOURCE_INVALID


class Session(GnuCashCoreClass):
    """A GnuCash book editing session

    To commit changes to the session you may need to call save,
    (this is always the case with the file backend).

    When you're down with a session you may need to call end()

    Every Session has a Book in the book attribute, which you'll definitely
    be interested in, as every GnuCash entity (Transaction, Split, Vendor,
    Invoice..) is associated with a particular book where it is stored.
    """

    # Declarations for the dynamically registered methods.
    # See libgnucash/engine/qofsession.h and qofsession.cpp.

    @bind_gnucash_method("qof_session_begin")
    def begin(self, new_uri=None, mode=SessionOpenMode.SESSION_NORMAL_OPEN):
        """Open the backend for a book without loading its contents.

        Raises GnuCashBackendException on reported backend errors. Legacy
        boolean opening arguments are accepted for compatibility.

        Args:
            new_uri: URI or file path identifying the data store.
            mode: SessionOpenMode controlling creation, overwrite, read-only
                access and locking.
        """

    @bind_gnucash_method("qof_session_load")
    def load(self, percentage_func=None):
        """Load the book from the opened backend.

        Raises GnuCashBackendException on reported backend errors.

        Args:
            percentage_func: Native QofPercentageFunc-compatible progress
                callback (message, percent), or None for no callback. Pass
                positionally.
        """

    @bind_gnucash_method("qof_session_save")
    def save(self, percentage_func=None):
        """Persist the changes in the book through its backend.

        Raises GnuCashBackendException on reported backend errors.

        Args:
            percentage_func: Native QofPercentageFunc-compatible progress
                callback (message, percent), or None for no callback. Pass
                positionally.
        """

    @bind_gnucash_method("qof_session_safe_save")
    def safe_save(self, percentage_func):
        """Rewrite the data store using the backend safe-save operation.

        For SQL backends this can rebuild the database tables. Backend support
        is required.

        Args:
            percentage_func: Native QofPercentageFunc-compatible progress
                callback (message, percent), or None for no callback.
        """

    @bind_gnucash_method("qof_session_end")
    def end(self):
        """Close the session and release its backend lock.

        Save pending file-backend changes before ending the session. Ending a
        session does not undo changes already committed to a database.
        """

    @bind_gnucash_method("qof_session_destroy")
    def destroy(self):
        """Dispose of the native session and its resources.

        Do not use the session after destroying it.
        """

    @bind_gnucash_method("qof_session_get_book")
    def get_book(self):
        """Return the Book associated with the session."""

    @bind_gnucash_method("qof_session_get_backend")
    def get_backend(self):
        """Return the native backend associated with the session."""

    @bind_gnucash_method("qof_session_get_url")
    def get_url(self):
        """Return the URI of the session data store."""

    @bind_gnucash_method("qof_session_get_file_path")
    def get_file_path(self):
        """Return the backend file path, if available."""

    @bind_gnucash_method("qof_session_get_error")
    def get_error(self):
        """Return the current backend error code without clearing it."""

    @bind_gnucash_method("qof_session_get_error_message")
    def get_error_message(self):
        """Return the message associated with the current backend error."""

    @bind_gnucash_method("qof_session_pop_error")
    def pop_error(self):
        """Retrieve and clear the current backend error code."""

    @bind_gnucash_method("qof_session_ensure_all_data_loaded")
    def ensure_all_data_loaded(self):
        """Ask the backend to load any book data not yet loaded."""

    @bind_gnucash_method("qof_session_events_pending")
    def events_pending(self):
        """Check for pending backend events.

        The current QOF implementation always returns False.
        """

    @bind_gnucash_method("qof_session_process_events")
    def process_events(self):
        """Process pending backend events.

        The current QOF implementation does not process events and returns
        False.
        """

    @bind_gnucash_method("qof_session_save_in_progress")
    def save_in_progress(self):
        """Return whether a save operation is currently in progress."""

    @bind_gnucash_method("qof_session_swap_data")
    def swap_data(self, other_session):
        """Exchange the books held by two sessions.

        Args:
            other_session: Session whose book is to be exchanged with this
                session.
        """

    @bind_gnucash_method("qof_session_export")
    def export(self, real_session, percentage_func):
        """Export the source book account hierarchy to this session.

        Returns whether the export succeeded. This is an account-tree export,
        not a complete export of transactions.

        Args:
            real_session: Source Session containing the book to export.
            percentage_func: Native QofPercentageFunc-compatible progress
                callback (message, percent), or None for no callback.
        """

    @deprecated_args_session_init
    def __init__(self, book_uri=None, mode=None, instance=None, book=None):
        """!
        A convenient constructor that allows you to specify a book URI,
        begin the session, and load the book.

        This can give you the power of calling
        qof_session_new, qof_session_begin, and qof_session_load all in one!

        qof_session_load is only called if url scheme is "xml" and
        mode is SESSION_NEW_STORE or SESSION_NEW_OVERWRITE

        @param book_uri must be a string in the form of a URI/URL. The access
        method specified depends on the loaded backends. Paths may be relative
        or absolute.  If the path is relative, that is if the argument is
        "file://somefile.xml", then the current working directory is
        assumed. Customized backends can choose to search other
        application-specific directories or URI schemes as well.
        It be None to skip the calls to qof_session_begin and
        qof_session_load.

        @param instance argument can be passed if new Session is used as a
        wrapper for an existing session instance

        @param mode The SessionOpenMode.
        @note SessionOpenMode replaces deprecated ignore_lock, is_new and force_new.

        @par SessionOpenMode
        `SESSION_NORMAL_OPEN`: Find an existing file or database at the provided uri and
        open it if it is unlocked. If it is locked post a QOF_BACKEND_LOCKED error.
        @par
        `SESSION_NEW_STORE`: Check for an existing file or database at the provided
        uri and if none is found, create it. If the file or database exists post a
        QOF_BACKED_STORE_EXISTS and return.
        @par
        `SESSION_NEW_OVERWRITE`: Create a new file or database at the provided uri,
        deleting any existing file or database.
        @par
        `SESSION_READ_ONLY`: Find an existing file or database and open it without
        disturbing the lock if it exists or setting one if not. This will also set a
        flag on the book that will prevent many elements from being edited and will
        prevent the backend from saving any edits.
        @par
        `SESSION_BREAK_LOCK`: Find an existing file or database, lock it, and open
        it. If there is already a lock replace it with a new one for this session.

        @par Errors
        qof_session_begin() signals failure by queuing errors. After it completes use
        qof_session_get_error() and test that the value is `ERROR_BACKEND_NONE` to
        determine that the session began successfully.

        @exception as begin() and load() are wrapped with raise_backend_errors_after_call()
        this function can raise a GnuCashBackendException. If it does,
        you don't need to cleanup and call end() and destroy(), that is handled
        for you, and the exception is raised.
        """
        if instance is not None:
            GnuCashCoreClass.__init__(self, instance=instance)
        else:
            if book is None:
                book = Book()
            GnuCashCoreClass.__init__(self, book)

        if book_uri is not None:
            try:
                if mode is None:
                    mode = SessionOpenMode.SESSION_NORMAL_OPEN
                self.begin(book_uri, mode)
                is_new = mode in (SessionOpenMode.SESSION_NEW_STORE, SessionOpenMode.SESSION_NEW_OVERWRITE)
                if not is_new:
                    self.load()
            except GnuCashBackendException as backend_exception:
                self.end()
                self.destroy()
                raise

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        # Roll back changes on exception by not calling save. Only works for XMl backend.
        if not exc_type:
            self.save()
        self.end()
        self.destroy()

    def raise_backend_errors(self, called_function="qof_session function"):
        """Raises a GnuCashBackendException if there are outstanding
        QOF_BACKEND errors.

        set called_function to name the function that was last called
        """
        errors = self.pop_all_errors()
        if errors != ():
            raise GnuCashBackendException(
                "call to %s resulted in the "
                "following errors, %s" % (called_function, backend_error_dict[errors[0]]),
                errors )

    def generate_errors(self):
        """A generator that yields any outstanding QofBackend errors
        """
        while self.get_error() is not ERR_BACKEND_NO_ERR:
            error = self.pop_error()
            yield error

    def pop_all_errors(self):
        """Returns any accumulated qof backend errors as a tuple
        """
        return tuple( self.generate_errors() )

    # STATIC METHODS
    @staticmethod
    def raise_backend_errors_after_call(function, *args, **kwargs):
        """A function decorator that results in a call to
        raise_backend_errors after execution.
        """
        def new_function(self, *args, **kwargs):
            return_value = function(self, *args, **kwargs)
            self.raise_backend_errors(function.__name__)
            return return_value
        return new_function

@doxygen_docstring
class Book(GnuCashCoreClass):
    """!Container for the entities belonging to one GnuCash book.

    Accounts, transactions, splits, commodities and business objects belong
    to a book. Pass the appropriate book when creating these entities.

    Obtain a book from an open @ref python::gnucash_core::Session "Session"
    using its book property or get_book() method. A session manages access
    to the backing store. Alternatively, Book() allocates a new in-memory
    book via the native constructor. Book(instance=existing_book) wraps
    an existing native book or Book without allocating a new one.

    @note The wrapper does not itself open, save or close a backing store.
    Objects obtained from a session must not be used after that session
    has destroyed their native book.
    @see @ref python::gnucash_core::Session "Session"
    @see @ref ::qof_book_new() "qof_book_new() (native C API)"
    """
    @bind_gnucash_method("gnc_book_get_root_account")
    def get_root_account(self):
        """!Return the root account of this book.

        The native getter can create a root account when none exists and the
        book is not shutting down.
        @return The root @ref python::gnucash_core::Account "Account", or None if unavailable.
        @see @ref python::gnucash_core::Book::set_root_account() "set_root_account()"
        @see @ref ::gnc_book_get_root_account() "gnc_book_get_root_account() (native C API)"
        """

    @bind_gnucash_method("gnc_book_set_root_account")
    def set_root_account(self, account):
        """!Set the root account of this book.

        @param account The root @ref python::gnucash_core::Account "Account" for this book.
            It must belong to this book; do not pass None.
        @warning Replacing the root destroys the old root account. Do not retain
            references to objects destroyed during that operation.
        @see @ref python::gnucash_core::Book::get_root_account() "get_root_account()"
        @see @ref ::gnc_book_set_root_account() "gnc_book_set_root_account() (native C API)"
        """

    @bind_gnucash_method("gnc_commodity_table_get_table")
    def get_table(self):
        """!Return the book's commodity table (GncCommodityTable).

        @return The @ref python::gnucash_core::GncCommodityTable "GncCommodityTable" for this book, or None if unavailable.
            The table belongs to the book.
        @see @c gnc_commodity_table_get_table() (native C/SWIG API)
        """

    @bind_gnucash_method("gnc_pricedb_get_db")
    def get_price_db(self):
        """!Return the book's price database (GncPriceDB).

        @return The @ref python::gnucash_core::GncPriceDB "GncPriceDB" for this book, or None if unavailable.
            The database belongs to the book.
        @see @c gnc_pricedb_get_db() (native C/SWIG API)
        """

    @bind_gnucash_method("qof_book_new", signature=False)
    def new(self, *meth_func_args, **meth_func_kargs):
        """!The automatically imported native book constructor.

        @warning This existing instance method forwards the current book to
            qof_book_new(), which takes no arguments; it is not a usable
            instance-method constructor. Use Book() instead.
        @see @ref ::qof_book_new() "qof_book_new() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_backend")
    def get_backend(self):
        """!Return the backend pointer associated with this book.

        @return The native QofBackend handle exposed through SWIG, or None if no
            backend is associated with the book.
        @note This is a low-level handle, not a Session or a storage URI.
        @see @ref python::gnucash_core::Book::set_backend() "set_backend()"
        @see @c qof_book_get_backend() (native C/SWIG API)
        """

    @bind_gnucash_method("qof_book_set_backend")
    def set_backend(self, backend):
        """!Assign a native backend pointer to this book.

        @param backend A native QofBackend handle (use a positional argument).
        @warning This only assigns the pointer; it does not open or close a
            backend, manage its ownership or establish a session. Use Session
            for normal access to a backing store.
        @see @ref python::gnucash_core::Book::get_backend() "get_backend()"
        @see @c qof_book_set_backend() (native C/SWIG API)
        """

    @bind_gnucash_method("qof_book_shutting_down")
    def shutting_down(self):
        """!Return whether this book is being shut down.

        @return True if the native book is shutting down, otherwise False.
        @see @ref ::qof_book_shutting_down() "qof_book_shutting_down() (native C API)"
        """

    @bind_gnucash_method("qof_book_session_not_saved")
    def session_not_saved(self):
        """!Return whether a non-empty book has unsaved session changes.

        @return True if the book is non-empty and its session-dirty flag is set.
        @note SQL backends normally write commits immediately; file backends
            may defer writing until the book is saved. This is the native flag,
            not an independent check of storage durability.
        @see @ref ::qof_book_session_not_saved() "qof_book_session_not_saved() (native C API)"
        """

    @bind_gnucash_method("qof_book_use_trading_accounts")
    def use_trading_accounts(self):
        """!Return whether the book uses trading accounts.

        @return True when the trading-accounts option is enabled, otherwise False.
        @see @ref ::qof_book_use_trading_accounts() "qof_book_use_trading_accounts() (native C API)"
        """

    @bind_gnucash_method("qof_book_use_split_action_for_num_field")
    def use_split_action_for_num_field(self):
        """!Return which field this book uses as the Num field.

        @return True for the split action field, False for the transaction number field.
        @see @ref ::qof_book_use_split_action_for_num_field() "qof_book_use_split_action_for_num_field() (native C API)"
        """

    @bind_gnucash_method("qof_book_uses_autoreadonly")
    def uses_autoreadonly(self):
        """!Return whether automatic read-only transactions are enabled.

        @return True if the configured number of auto-read-only days is nonzero.
        @see @ref python::gnucash_core::Book::get_num_days_autoreadonly() "get_num_days_autoreadonly()"
        @see @ref python::gnucash_core::Book::get_autoreadonly_gdate() "get_autoreadonly_gdate()"
        @see @ref ::qof_book_uses_autoreadonly() "qof_book_uses_autoreadonly() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_num_days_autoreadonly")
    def get_num_days_autoreadonly(self):
        """!Return the configured auto-read-only age in days.

        @return The integer number of days; zero disables automatic read-only.
        @see @ref python::gnucash_core::Book::uses_autoreadonly() "uses_autoreadonly()"
        @see @ref python::gnucash_core::Book::get_autoreadonly_gdate() "get_autoreadonly_gdate()"
        @see @ref ::qof_book_get_num_days_autoreadonly() "qof_book_get_num_days_autoreadonly() (native C API)"
        """

    @bind_gnucash_method("qof_book_reset_num_days_autoreadonly_cache")
    def reset_num_days_autoreadonly_cache(self):
        """!Invalidate the cached auto-read-only day count.

        The next getter reads the book option again. This does not change
        the configured number of days.
        @see @ref python::gnucash_core::Book::get_num_days_autoreadonly() "get_num_days_autoreadonly()"
        @see @ref ::qof_book_reset_num_days_autoreadonly_cache() "qof_book_reset_num_days_autoreadonly_cache() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_autoreadonly_gdate")
    def get_autoreadonly_gdate(self):
        """!Return the date threshold for automatic read-only transactions.

        Transactions posted before today minus the configured positive number
        of days are considered read-only by this rule.
        @return The GDate result as exposed by SWIG, or None if the number of
            days is not positive.
        @note The native result is newly allocated. The Python representation
            and ownership are determined by the SWIG typemaps.
        @see @ref python::gnucash_core::Book::get_num_days_autoreadonly() "get_num_days_autoreadonly()"
        @see @ref ::qof_book_get_autoreadonly_gdate() "qof_book_get_autoreadonly_gdate() (native C API)"
        """

    @bind_gnucash_method("qof_book_set_default_invoice_report")
    def set_default_invoice_report(self, guid, name):
        """!Set the default report used to print invoices.

        @param guid Encoded report GUID string (not a GUID wrapper object).
        @param name The report name as a string.
        @note Updates the stored book option and marks the book dirty when the
            combined value changes. Neither argument should be None.
        @see @ref python::gnucash_core::Book::get_default_invoice_report_guid() "get_default_invoice_report_guid()"
        @see @ref python::gnucash_core::Book::get_default_invoice_report_name() "get_default_invoice_report_name()"
        @see @ref ::qof_book_set_default_invoice_report() "qof_book_set_default_invoice_report() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_default_invoice_report_guid")
    def get_default_invoice_report_guid(self):
        """!Return the default invoice report GUID.

        @return The encoded GUID string, or None if the stored report setting
            is absent or does not contain a valid-length GUID component.
        @see @ref python::gnucash_core::Book::set_default_invoice_report() "set_default_invoice_report()"
        @see @ref ::qof_book_get_default_invoice_report_guid() "qof_book_get_default_invoice_report_guid() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_default_invoice_report_name")
    def get_default_invoice_report_name(self):
        """!Return the default invoice report name.

        @return The stored report name string (possibly empty), or None if the
            setting is absent or its GUID component has the wrong length.
        @see @ref python::gnucash_core::Book::set_default_invoice_report() "set_default_invoice_report()"
        @see @ref ::qof_book_get_default_invoice_report_name() "qof_book_get_default_invoice_report_name() (native C API)"
        """

    @bind_gnucash_method("qof_book_get_default_invoice_report_timeout")
    def get_default_invoice_report_timeout(self):
        """!Return the configured default invoice report selection timeout.

        @return The stored timeout as a floating-point number, or zero when unset.
        @see @ref ::qof_book_get_default_invoice_report_timeout() "qof_book_get_default_invoice_report_timeout() (native C API)"
        """

    @bind_gnucash_method("qof_book_increment_and_format_counter", required=False)
    def increment_and_format_counter(self, counter_name):
        """!Advance a named book counter and return its formatted value.

        @param counter_name The non-empty name of the counter to increment.
        @return The new counter value as a formatted string, or None on error.
        @warning This changes the stored counter and marks the book dirty. An
            error while formatting can occur after the increment has been saved.
            Do not use this method just to inspect the current counter.
        @exception AttributeError If the native function is not exported by SWIG.
            The existing Python wrapper is retained even in such builds.
        @see @ref ::qof_book_increment_and_format_counter() "qof_book_increment_and_format_counter() (native C API)"
        """

    @doxygen_docstring
    def InvoiceLookup(self, guid):
        """!Look up an Invoice by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the invoice.
        @return The matching @ref python::gnucash_business::Invoice "Invoice", or None if not found.
        @see @c gncInvoiceLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Invoice
        return self.do_lookup_create_oo_instance(
            gncInvoiceLookup, Invoice, guid.get_instance() )

    @doxygen_docstring
    def EntryLookup(self, guid):
        """!Look up an Entry by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the entry.
        @return The matching @ref python::gnucash_business::Entry "Entry", or None if not found.
        @see @c gncEntryLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Entry
        return self.do_lookup_create_oo_instance(
            gncEntryLookup, Entry, guid.get_instance() )

    @doxygen_docstring
    def CustomerLookup(self, guid):
        """!Look up a Customer by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the customer.
        @return The matching @ref python::gnucash_business::Customer "Customer", or None if not found.
        @see @c gncCustomerLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Customer
        return self.do_lookup_create_oo_instance(
            gncCustomerLookup, Customer, guid.get_instance())

    @doxygen_docstring
    def JobLookup(self, guid):
        """!Look up a Job by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the job.
        @return The matching @ref python::gnucash_business::Job "Job", or None if not found.
        @see @c gncJobLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Job
        return self.do_lookup_create_oo_instance(
            gncJobLookup, Job, guid.get_instance() )

    @doxygen_docstring
    def VendorLookup(self, guid):
        """!Look up a Vendor by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the vendor.
        @return The matching @ref python::gnucash_business::Vendor "Vendor", or None if not found.
        @see @c gncVendorLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Vendor
        return self.do_lookup_create_oo_instance(
            gncVendorLookup, Vendor, guid.get_instance() )

    @doxygen_docstring
    def EmployeeLookup(self, guid):
        """!Look up an Employee by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the employee.
        @return The matching @ref python::gnucash_business::Employee "Employee", or None if not found.
        @see @c gncEmployeeLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Employee
        return self.do_lookup_create_oo_instance(
            gncEmployeeLookup, Employee, guid.get_instance() )

    @doxygen_docstring
    def TaxTableLookup(self, guid):
        """!Look up a TaxTable by GUID in this book.

        @param guid The @ref python::gnucash_core::GUID "GUID" identifying the taxtable.
        @return The matching @ref python::gnucash_business::TaxTable "TaxTable", or None if not found.
        @see @c gncTaxTableLookup() (native C/SWIG API)
        """
        from gnucash.gnucash_business import TaxTable
        return self.do_lookup_create_oo_instance(
            gncTaxTableLookup, TaxTable, guid.get_instance() )

    @doxygen_docstring
    def TaxTableLookupByName(self, name):
        """!Look up a tax table by name in this book.

        @param name The tax table name as a string.
        @return The matching @ref python::gnucash_business::TaxTable "TaxTable", or None if not found.
        @see @ref python::gnucash_core::Book::TaxTableLookup() "TaxTableLookup()"
        @see @c gncTaxTableLookupByName() (native C/SWIG API)
        """
        from gnucash.gnucash_business import TaxTable
        return self.do_lookup_create_oo_instance(
            gncTaxTableLookupByName, TaxTable, name)

    @doxygen_docstring
    def TaxTableGetTables(self):
        """!Return the tax tables exposed by the native table-list function.

        @return A list of @ref python::gnucash_business::TaxTable "TaxTable" wrappers for entries returned by
            the native function.
        @see @c gncTaxTableGetTables() (native C/SWIG API)
        """
        from gnucash.gnucash_business import TaxTable
        return [ TaxTable(instance=item) for item in gncTaxTableGetTables(self.instance) ]

    @doxygen_docstring
    def BillLookupByID(self, id):
        """!Look up a Bill by its business ID in this book.

        @param id The bill ID as a string, not an object GUID.
        @return The matching @ref python::gnucash_business::Bill "Bill", or None if not found.
        @see @c gnc_search_bill_on_id() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Bill
        return self.do_lookup_create_oo_instance(
            gnc_search_bill_on_id, Bill, id)

    @doxygen_docstring
    def InvoiceLookupByID(self, id):
        """!Look up an Invoice by its business ID in this book.

        @param id The invoice ID as a string, not an object GUID.
        @return The matching @ref python::gnucash_business::Invoice "Invoice", or None if not found.
        @see @c gnc_search_invoice_on_id() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Invoice
        return self.do_lookup_create_oo_instance(
            gnc_search_invoice_on_id, Invoice, id)

    @doxygen_docstring
    def CustomerLookupByID(self, id):
        """!Look up a Customer by its business ID in this book.

        @param id The customer ID as a string, not an object GUID.
        @return The matching @ref python::gnucash_business::Customer "Customer", or None if not found.
        @see @c gnc_search_customer_on_id() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Customer
        return self.do_lookup_create_oo_instance(
            gnc_search_customer_on_id, Customer, id)

    @doxygen_docstring
    def VendorLookupByID(self, id):
        """!Look up a Vendor by its business ID in this book.

        @param id The vendor ID as a string, not an object GUID.
        @return The matching @ref python::gnucash_business::Vendor "Vendor", or None if not found.
        @see @c gnc_search_vendor_on_id() (native C/SWIG API)
        """
        from gnucash.gnucash_business import Vendor
        return self.do_lookup_create_oo_instance(
            gnc_search_vendor_on_id, Vendor, id)

    @doxygen_docstring
    def InvoiceNextID(self, customer):
      """!Request the next invoice ID for the specified customer.

      @param customer The @ref python::gnucash_business::Customer "Customer" whose end owner is passed to
          the native invoice ID function.
      @return The next ID returned by the native function.
      @warning This is an ID allocation operation, not a read-only lookup.
      @see @c gncInvoiceNextID() (native C/SWIG API)
      """
      from gnucash.gnucash_core_c import gncInvoiceNextID
      return gncInvoiceNextID(self.get_instance(),customer.GetEndOwner().get_instance()[1])

    @doxygen_docstring
    def BillNextID(self, vendor):
      """!Request the next bill ID for the specified vendor.

      @param vendor The @ref python::gnucash_business::Vendor "Vendor" whose end owner is passed to
          the native invoice ID function.
      @return The next ID returned by the native function.
      @warning This is an ID allocation operation, not a read-only lookup.
      @see @c gncInvoiceNextID() (native C/SWIG API)
      """
      from gnucash.gnucash_core_c import gncInvoiceNextID
      return gncInvoiceNextID(self.get_instance(),vendor.GetEndOwner().get_instance()[1])

    @doxygen_docstring
    def CustomerNextID(self):
      """!Request the next customer ID for this book.

      @return The next ID returned by the native function.
      @warning This is an ID allocation operation, not a read-only lookup.
      @see @c gncCustomerNextID() (native C/SWIG API)
      """
      from gnucash.gnucash_core_c import gncCustomerNextID
      return gncCustomerNextID(self.get_instance())

    @doxygen_docstring
    def VendorNextID(self):
      """!Request the next vendor ID for this book.

      @return The next ID returned by the native function.
      @warning This is an ID allocation operation, not a read-only lookup.
      @see @c gncVendorNextID() (native C/SWIG API)
      """
      from gnucash.gnucash_core_c import gncVendorNextID
      return gncVendorNextID(self.get_instance())

class GncNumeric(GnuCashCoreClass):
    """Object used by GnuCash to store all numbers. Always consists of a
    numerator and denominator.

    The constants GNC_DENOM_AUTO,
    GNC_HOW_RND_FLOOR, GNC_HOW_RND_CEIL, GNC_HOW_RND_TRUNC,
    GNC_HOW_RND_PROMOTE, GNC_HOW_RND_ROUND_HALF_DOWN,
    GNC_HOW_RND_ROUND_HALF_UP, GNC_HOW_RND_ROUND, GNC_HOW_RND_NEVER,
    GNC_HOW_DENOM_EXACT, GNC_HOW_DENOM_REDUCE, GNC_HOW_DENOM_LCD,
    and GNC_HOW_DENOM_FIXED are available for arithmetic
    functions like GncNumeric.add

    Look at gnc-numeric.h to see how to use these
    """

    def __init__(self, *args, **kargs):
        """Constructor that supports the following formats:
        * No arguments defaulting to zero: eg. GncNumeric() == 0/1
        * A integer: e.g. GncNumeric(1) == 1/1
        * Numerator and denominator intager pair: eg. GncNumeric(1, 2) == 1/2
        * A floating point number: e.g. GncNumeric(0.5) == 1/2
        * A floating point number with defined conversion: e.g.
          GncNumeric(0.5, GNC_DENOM_AUTO,
                    GNC_HOW_DENOM_FIXED | GNC_HOW_RND_NEVER) == 1/2
        * A string: e.g. GncNumeric("1/2") == 1/2
        """
        if 'instance' not in kargs:
            kargs['instance'] = GncNumeric.__args_to_instance(args)
        GnuCashCoreClass.__init__(self, [], **kargs)

    def __setattr__(self, name, value):
        # num and denom are read-only accessor methods, not writable fields.
        if name in ('num', 'denom'):
            raise AttributeError(
                "Cannot assign to '%s': it is a read-only accessor method on "
                "GncNumeric, not a writable field, so the assignment would not "
                "change the value. Construct a new value instead, e.g. "
                "GncNumeric(numerator, denominator)." % name)
        super().__setattr__(name, value)

    @staticmethod
    def __args_to_instance(args):
        if len(args) == 0:
            return gnc_numeric_zero()
        elif len(args) == 1:
            arg = args[0]
            if isinstance(arg, int):
                return gnc_numeric_create(arg, 1)
            elif isinstance(arg, float):
                return double_to_gnc_numeric(arg, GNC_DENOM_AUTO, GNC_HOW_DENOM_FIXED | GNC_HOW_RND_NEVER)
            elif isinstance(arg, str):
                instance = gnc_numeric_from_string(arg)
                if gnc_numeric_check(instance):
                    raise TypeError('Failed to convert to GncNumeric: ' + str(args))
                return instance
            elif isinstance(arg, GncNumeric):
                return arg.instance
            else:
                raise TypeError('Only single int/float/str/GncNumeric allowed: ' + str(args))
        elif len(args) == 2:
            if isinstance(args[0], int) and isinstance(args[1], int):
                return gnc_numeric_create(*args)
            else:
                raise TypeError('Only two ints allowed: ' + str(args))
        elif len(args) == 3:
            if isinstance(args[0], float) \
                and isinstance(args[1], int) \
                and type(args[2]) == type(GNC_HOW_DENOM_FIXED):
                return double_to_gnc_numeric(*args)
            else:
                raise TypeError('Only (float, int, GNC_HOW_RND_*) allowed: ' + str(args))
        else:
            raise TypeError('Required single int/float/str or two ints: ' + str(args))

    # from https://docs.python.org/3/library/numbers.html#numbers.Integral
    # and https://github.com/python/cpython/blob/3.7/Lib/fractions.py

    def _operator_fallbacks(monomorphic_operator, fallback_operator):
        """fallbacks are not needed except for method name,
        keep for possible later use"""
        def forward(a, b):
            if isinstance(b, GncNumeric):
                return monomorphic_operator(a, b)
            if isinstance(b, (int, float)):
                return monomorphic_operator(a, GncNumeric(b))
            else:
                return NotImplemented
        forward.__name__ = '__' + fallback_operator.__name__ + '__'
        forward.__doc__ = monomorphic_operator.__doc__

        def reverse(b, a):
            # b is self, the right-hand operand; a is the left-hand one.
            if isinstance(a, (GncNumeric, int, float)):
                return forward(GncNumeric(a), b)
            else:
                return NotImplemented
        reverse.__name__ = '__r' + fallback_operator.__name__ + '__'
        reverse.__doc__ = monomorphic_operator.__doc__

        return forward, reverse

    def _add(a, b):
        return a.add(b, GNC_DENOM_AUTO, GNC_HOW_RND_ROUND)

    def _sub(a, b):
        return a.sub(b, GNC_DENOM_AUTO, GNC_HOW_RND_ROUND)

    def _mul(a, b):
        return a.mul(b, GNC_DENOM_AUTO, GNC_HOW_RND_ROUND)

    def _div(a, b):
        return a.div(b, GNC_DENOM_AUTO, GNC_HOW_RND_ROUND)

    def _floordiv(a, b):
        return a.div(b, 1, GNC_HOW_RND_FLOOR)

    __add__, __radd__ = _operator_fallbacks(_add, operator.add)
    __iadd__ = __add__
    __sub__, __rsub__ = _operator_fallbacks(_sub, operator.sub)
    __isub__ = __sub__
    __mul__, __rmul__ = _operator_fallbacks(_mul, operator.mul)
    __imul__ = __mul__
    __truediv__, __rtruediv__ = _operator_fallbacks(_div, operator.truediv)
    __itruediv__ = __truediv__
    __floordiv__, __rfloordiv__ = _operator_fallbacks(_floordiv, operator.floordiv)
    __ifloordiv__ = __floordiv__

    # Comparisons derived from https://github.com/python/cpython/blob/3.7/Lib/fractions.py
    def _lt(a, b):
        return a.compare(b) == -1

    def _gt(a, b):
        return a.compare(b) == 1

    def _le(a, b):
        return a.compare(b) in (0,-1)

    def _ge(a, b):
        return a.compare(b) in (0,1)

    def _eq(a, b):
        return a.compare(b) == 0

    def _richcmp(self, other, op):
        """Helper for comparison operators, for internal use only.
        Implement comparison between a GncNumeric instance `self`,
        and either another GncNumeric instance, an int or a float
        `other`.  If `other` is not an instance of that kind, return
        NotImplemented. `op` should be one of the six standard
        comparison operators. The comparisons are based on
        GncNumeric.compare().
        """
        import math
        if isinstance(other, GncNumeric):
            return op(other)
        elif isinstance(other, (int, float)):
            return op(GncNumeric(other))
        else:
            return NotImplemented

    def __lt__(a, b):
        """a < b"""
        return a._richcmp(b, a._lt)

    def __gt__(a, b):
        """a > b"""
        return a._richcmp(b, a._gt)

    def __le__(a, b):
        """a <= b"""
        return a._richcmp(b, a._le)

    def __ge__(a, b):
        """a >= b"""
        return a._richcmp(b, a._ge)

    def __eq__(a, b):
        """a == b"""
        return a._richcmp(b, a._eq)

    def __bool__(a):
        """a != 0"""
        return bool(a.num())

    def __float__(self):
        return self.to_double()

    def __int__(self):
        return int(self.to_fraction())

    def __pos__(a):
        """+a"""
        return GncNumeric(a.num(), a.denom())

    def __neg__(a):
        """-a"""
        return a.neg()

    def __abs__(a):
        """abs(a)"""
        return a.abs()

    def to_fraction(self):
        from fractions import Fraction
        # A negative denominator multiplies: 3/-100 is 300.
        if self.denom() < 0:
            return Fraction(self.num() * -self.denom())
        return Fraction(self.num(), self.denom())

    def __str__(self):
        """Returns a human readable numeric value string as UTF8."""
        return gnc_numeric_to_string(self.instance)

class GncPrice(GnuCashCoreClass):
    '''
    Each priceEach price in the database represents an "instantaneous"
    quote for a given commodity with respect to another commodity.
    For example, a given price might represent the value of LNUX in USD on 2001-02-03.

    Fields:
      * commodity: the item being priced.
      * currency: the denomination of the value of the item being priced.
      * value: the value of the item being priced.
      * time: the time the price was valid.
      * source: describes how the price was created. The string form used by
      set_source_string() / get_source_string() must be one of the recognized
      PriceSource values; set_source_string() raises ValueError otherwise.
      * type: the type of quote - types possible right now are bid, ask, last, nav, and
      unknown.Each price in the database represents an "instantaneous" quote for a given
      commodity with respect to another commodity.
      For example, a given price might represent the value of LNUX in USD on 2001-02-03.

      See also https://code.gnucash.org/docs/head/group__Price.html
    '''
    _new_instance = 'gnc_price_create'
GncPrice.add_methods_with_prefix('gnc_price_')

# Deprecate set_source_string() in favour of set_source() with a PriceSource
# member. While it exists, guard it: the C setter maps a fixed set of canonical
# strings to the PriceSource enum and silently leaves the source unchanged for
# anything else, so a typo or obsolete string would change nothing -- detect
# that (the round-tripped source no longer equals the input) and raise instead.
_gnc_price_set_source_string = GncPrice.set_source_string
def _deprecated_set_source_string(self, source):
    """Deprecated: use set_source() with a PriceSource member.

    Still raises ValueError if `source` is not a recognized PriceSource string
    (the underlying C setter would otherwise leave the source unchanged)."""
    _gnc_price_set_source_string(self, source)
    if self.get_source_string() != source:
        raise ValueError(
            "%r is not a recognized price source string, so set_source_string() "
            "left the source unchanged. Use set_source() with a PriceSource "
            "member, e.g. set_source(PriceSource.FINANCE_QUOTE)." % (source,))
# Report the deprecation under the public method name, not the wrapper's.
_deprecated_set_source_string.__name__ = 'set_source_string'
_deprecated_set_source_string.__qualname__ = 'GncPrice.set_source_string'
GncPrice.set_source_string = deprecated(
    "use set_source() with a PriceSource member, e.g. "
    "price.set_source(PriceSource.FINANCE_QUOTE)")(_deprecated_set_source_string)


class GncPriceDB(GnuCashCoreClass):
    '''
    a simple price database for gnucash.
    The PriceDB is intended to be a database of price quotes, or more specifically,
    a database of GNCPrices. For the time being, it is still a fairly simple
    database supporting only fairly simple queries. It is expected that new
    queries will be added as needed, and that there is some advantage to delaying
    complex queries for now in the hope that we get a real DB implementation
    before they're really needed.

    Every QofBook contains a GNCPriceDB, accessible via gnc_pricedb_get_db.

    Definition in file gnc-pricedb.h.
    See also https://code.gnucash.org/docs/head/gnc-pricedb_8h.html
    '''

@deprecated("Use gnc_pricedb_latest_before_t64")
def gnc_pricedb_lookup_latest_before_t64(self, commodity, currency, date):
    return self.lookup_nearest_before_t64(commodity, currency, date)

GncPriceDB.add_method('gnc_pricedb_lookup_latest_before_t64', 'lookup_latest_before_t64')

GncPriceDB.lookup_latest_before_t64 = method_function_returns_instance(GncPriceDB.lookup_latest_before_t64, GncPrice)

GncPriceDB.add_methods_with_prefix('gnc_pricedb_')
PriceDB_dict =  {
                'lookup_latest' : GncPrice,
                'lookup_nearest_in_time64' : GncPrice,
                'lookup_nearest_before_t64' : GncPrice,
                'nth_price' : GncPrice,
                'lookup_day_t64' : GncPrice,
                'convert_balance_latest_price' : GncNumeric,
                'convert_balance_nearest_price_t64' : GncNumeric,
                'convert_balance_nearest_before_price_t64' : GncNumeric,
                'get_latest_price' : GncNumeric,
                'get_nearest_price' : GncNumeric,
                'get_nearest_before_price' : GncNumeric,
                }
methods_return_instance(GncPriceDB,PriceDB_dict)
methods_return_instance_lists(
    GncPriceDB, { 'get_prices': GncPrice,
                  'lookup_latest_any_currency': GncPrice,
                  'lookup_nearest_before_any_currency_t64': GncPrice,
                  'lookup_nearest_in_time_any_currency_t64': GncPrice,
                })

class GncCommodity(GnuCashCoreClass): pass

class GncCommodityTable(GnuCashCoreClass):
    """A CommodityTable provides a way to store and lookup commodities.
    Commodities are primarily currencies, but other tradable things such as
    stocks, mutual funds, and material substances are possible.

    Users of this library should not create their own CommodityTable, instead
    the get_table method from the Book class should be used.

    This table is automatically populated with the GnuCash default commodity's
    which includes most of the world's currencies.
    """

    def _get_namespaces_py(self):
        return [ns.get_name() for ns in self.get_namespaces_list()]

class GncCommodityNamespace(GnuCashCoreClass):
    pass

class GncLot(GnuCashCoreClass):
    def GetInvoiceFromLot(self):
        from gnucash.gnucash_business import Invoice
        return self.do_lookup_create_oo_instance(
            gncInvoiceGetInvoiceFromLot, Invoice )

class Transaction(GnuCashCoreClass):
    """A GnuCash Transaction

    Consists of at least one (generally two) splits to represent a transaction
    between two accounts.


    Has a GetImbalance() method that returns a list of all the imbalanced
    currencies. Each list item is a two element tuple, the first element is
    the imbalanced commodity, the second element is the value.

    Warning, the commodity.get_instance() value can be None when there
    is no currency set for the transaction.
    """
    _new_instance = 'xaccMallocTransaction'

    # Declarations for the dynamically registered methods.
    # See libgnucash/engine/Transaction.h and Transaction.cpp.

    @bind_gnucash_method("xaccTransBeginEdit")
    def BeginEdit(self):
        """Begin editing the transaction and its splits.

        Edits can be nested; balance each BeginEdit with a CommitEdit or
        RollbackEdit as appropriate.
        """

    @bind_gnucash_method("xaccTransCommitEdit")
    def CommitEdit(self):
        """Finish an edit of the transaction and commit at the outermost edit
        level.
        """

    @bind_gnucash_method("xaccTransRollbackEdit")
    def RollbackEdit(self):
        """Revert the transaction and its splits to their state before the
        edit.
        """

    @bind_gnucash_method("xaccTransIsOpen")
    def IsOpen(self):
        """Return whether the transaction has an edit in progress."""

    @bind_gnucash_method("xaccTransDestroy")
    def Destroy(self):
        """Delete the transaction and its splits.

        If already editing, the deletion is finalized by committing the edit.
        Do not use the transaction after deletion.
        """

    @bind_gnucash_method("xaccTransClone")
    def Clone(self):
        """Create a new transaction in the same book with copied splits and
        metadata.
        """

    @bind_gnucash_method("xaccTransCloneNoKvp")
    def CloneNoKvp(self):
        """Create a copy of the transaction and splits without copying KVP
        metadata.
        """

    @bind_gnucash_method("xaccTransCopyToClipBoard")
    def CopyToClipBoard(self):
        """Return a native clipboard copy of the transaction.

        This copy is not a regular transaction; do not dereference it as one.
        """

    @bind_gnucash_method("xaccTransCopyOnto")
    def CopyOnto(self, to_trans):
        """Copy transaction data and splits onto an existing transaction.

        Args:
            to_trans: Destination transaction; existing splits are replaced.
        """

    @bind_gnucash_method("xaccTransCopyFromClipBoard")
    def CopyFromClipBoard(self, to_trans, from_acc, to_acc, no_date):
        """Copy transaction data from a clipboard transaction to a destination.

        Args:
            to_trans: Destination transaction; existing splits are replaced.
            from_acc: Source account to match when reassigning copied splits.
            to_acc: Replacement account for matching splits.
            no_date: If true, retain the destination posted date.
        """

    @bind_gnucash_method("xaccTransEqual")
    def Equal(self, other, check_guids, check_splits, check_balances,
              assume_ordered):
        """Compare this transaction with another transaction.

        Args:
            other: Transaction to compare.
            check_guids: Include GUIDs in the comparison.
            check_splits: Compare the splits as well as transaction fields.
            check_balances: Compare running split balances when checking
                splits.
            assume_ordered: Compare corresponding splits in their existing
                order.
        """

    @bind_gnucash_method("xaccTransOrder")
    def Order(self, other):
        """Compare transaction sort order.

        Returns a negative integer, zero or a positive integer according to the
        ordering.

        Args:
            other: Transaction to compare.
        """

    @bind_gnucash_method("xaccTransOrder_num_action")
    def Order_num_action(self, actna, other, actnb):
        """Compare transaction order with alternate number or action strings.

        Returns a negative integer, zero or a positive integer according to the
        ordering.

        Args:
            actna: Number/action sort string for this transaction.
            other: Transaction to compare.
            actnb: Number/action sort string for the other transaction.
        """

    @bind_gnucash_method("gncTransGetGUID")
    def GetGUID(self):
        """Return the transaction GUID."""

    @bind_gnucash_method("xaccTransGetNum")
    def GetNum(self):
        """Return the transaction number string."""

    @bind_gnucash_method("xaccTransSetNum")
    def SetNum(self, num):
        """Set the transaction number string.

        Args:
            num: Number or reference string.
        """

    @bind_gnucash_method("xaccTransGetDescription")
    def GetDescription(self):
        """Return the transaction description."""

    @bind_gnucash_method("xaccTransSetDescription")
    def SetDescription(self, desc):
        """Set the transaction description.

        Args:
            desc: Description text.
        """

    @bind_gnucash_method("xaccTransGetNotes")
    def GetNotes(self):
        """Return the transaction notes."""

    @bind_gnucash_method("xaccTransSetNotes")
    def SetNotes(self, notes):
        """Set the transaction notes.

        Args:
            notes: Notes text.
        """

    @bind_gnucash_method("xaccTransGetDocLink")
    def GetDocLink(self):
        """Return the document link associated with the transaction."""

    @bind_gnucash_method("xaccTransSetDocLink")
    def SetDocLink(self, doclink):
        """Set the document link associated with the transaction.

        Args:
            doclink: URI or path of the linked document.
        """

    @bind_gnucash_method("xaccTransGetTxnType")
    def GetTxnType(self):
        """Return the business transaction type inferred from its splits."""

    @bind_gnucash_method("xaccTransSetTxnType")
    def SetTxnType(self, type):
        """Store the transaction type code for compatibility with older data.

        Args:
            type: Single-character engine transaction type, such as invoice,
                payment or link.
        """

    @bind_gnucash_method("xaccTransGetIsClosingTxn")
    def GetIsClosingTxn(self):
        """Return whether this transaction is marked as a closing transaction.
        """

    @bind_gnucash_method("xaccTransSetIsClosingTxn")
    def SetIsClosingTxn(self, is_closing):
        """Set or clear the closing-transaction flag.

        Args:
            is_closing: True to identify the transaction as a closing
                transaction.
        """

    @bind_gnucash_method("xaccTransGetReadOnly")
    def GetReadOnly(self):
        """Return the explicit read-only reason, or None if no reason is set.
        """

    @bind_gnucash_method("xaccTransSetReadOnly")
    def SetReadOnly(self, reason):
        """Mark the transaction read-only.

        Args:
            reason: Text explaining why the transaction is read-only.
        """

    @bind_gnucash_method("xaccTransClearReadOnly")
    def ClearReadOnly(self):
        """Remove the explicit read-only reason."""

    @bind_gnucash_method("xaccTransIsReadonlyByPostedDate")
    def IsReadonlyByPostedDate(self):
        """Return whether the posted date falls in the book read-only period.
        """

    @bind_gnucash_method("xaccTransGetCurrency")
    def GetCurrency(self):
        """Return the GncCommodity used as the transaction currency."""

    @bind_gnucash_method("xaccTransSetCurrency")
    def SetCurrency(self, curr):
        """Set the currency in which split values are expressed.

        Args:
            curr: GncCommodity to use as the transaction currency.
        """

    @bind_gnucash_method("xaccTransGetDate")
    def GetDate(self):
        """Return the posted date of the transaction."""

    @bind_gnucash_method("xaccTransRetDatePosted")
    def RetDatePosted(self):
        """Return the posted date of the transaction."""

    @bind_gnucash_method("xaccTransGetDatePostedGDate")
    def GetDatePostedGDate(self):
        """Return the posted calendar date of the transaction."""

    @bind_gnucash_method("xaccTransGetDateEntered")
    def GetDateEntered(self):
        """Return the date and time the transaction was entered."""

    @bind_gnucash_method("xaccTransRetDateEntered")
    def RetDateEntered(self):
        """Return the date and time the transaction was entered."""

    @bind_gnucash_method("xaccTransRetDateDue")
    def RetDateDue(self):
        """Return the due date of the transaction used for business postings.
        """

    @bind_gnucash_method("xaccTransSetDate")
    def SetDate(self, day, mon, year):
        """Set the posted calendar date.

        Args:
            day: Day of the month (1-31).
            mon: Month (1-12).
            year: Full calendar year.
        """

    @bind_gnucash_method("xaccTransSetDatePostedGDate")
    def SetDatePostedGDate(self, date):
        """Set the posted calendar date.

        Args:
            date: Calendar date as accepted by the GDate binding.
        """

    @bind_gnucash_method("xaccTransSetDatePostedSecs")
    def SetDatePostedSecs(self, time):
        """Set the posted date using the time64 binding.

        Prefer SetDatePostedGDate or SetDatePostedSecsNormalized for calendar
        dates.

        Args:
            time: Date/time accepted by the time64 binding.
        """

    @bind_gnucash_method("xaccTransSetDatePostedSecsNormalized")
    def SetDatePostedSecsNormalized(self, time):
        """Set the posted date, normalizing the time component.

        Args:
            time: Date/time accepted by the time64 binding.
        """

    @bind_gnucash_method("xaccTransSetDateEnteredSecs")
    def SetDateEnteredSecs(self, time):
        """Set when the transaction was entered.

        Args:
            time: Entry date/time accepted by the time64 binding.
        """

    @bind_gnucash_method("xaccTransSetDateDue")
    def SetDateDue(self, time):
        """Set the transaction due date for business postings.

        Args:
            time: Due date/time accepted by the time64 binding.
        """

    @bind_gnucash_method("xaccTransCountSplits")
    def CountSplits(self):
        """Return the number of splits belonging to the transaction."""

    @bind_gnucash_method("xaccTransClearSplits")
    def ClearSplits(self):
        """Remove all splits from the transaction."""

    @bind_gnucash_method("xaccTransGetSplit")
    def GetSplit(self, i):
        """Return a Split at the specified index, or None if absent.

        Args:
            i: Zero-based split index.
        """

    @bind_gnucash_method("xaccTransGetSplitIndex")
    def GetSplitIndex(self, split):
        """Return the index of a split in the transaction, or -1 if absent.

        Args:
            split: Split to locate.
        """

    @bind_gnucash_method("xaccTransGetSplitList")
    def GetSplitList(self):
        """Return the transaction splits as a list of Split objects."""

    @bind_gnucash_method("xaccTransStillHasSplit")
    def StillHasSplit(self, split):
        """Check whether a split still belongs to the transaction.

        Args:
            split: Split to check, including during an edit.
        """

    @bind_gnucash_method("xaccTransFindSplitByAccount")
    def FindSplitByAccount(self, account):
        """Return the first Split in the specified account, or None.

        Args:
            account: Account whose split is sought.
        """

    @bind_gnucash_method("xaccTransSortSplits")
    def SortSplits(self):
        """Sort the transaction splits with debits before credits."""

    @bind_gnucash_method("xaccTransGetPaymentAcctSplitList")
    def GetPaymentAcctSplitList(self):
        """Return splits belonging to accounts suitable for business payments.
        """

    @bind_gnucash_method("xaccTransGetFirstPaymentAcctSplit")
    def GetFirstPaymentAcctSplit(self):
        """Return the first payment-account split, or None if absent."""

    @bind_gnucash_method("xaccTransGetAPARAcctSplitList")
    def GetAPARAcctSplitList(self, strict):
        """Return splits in accounts receivable or accounts payable.

        Args:
            strict: If true, include only splits in a business lot associated
                with an invoice or owner.
        """

    @bind_gnucash_method("xaccTransGetFirstAPARAcctSplit")
    def GetFirstAPARAcctSplit(self, strict):
        """Return the first receivable/payable split, or None if absent.

        Args:
            strict: If true, include only splits in a business lot associated
                with an invoice or owner.
        """

    @bind_gnucash_method("xaccTransHasReconciledSplits")
    def HasReconciledSplits(self):
        """Return whether the transaction contains any reconciled splits."""

    @bind_gnucash_method("xaccTransHasReconciledSplitsByAccount")
    def HasReconciledSplitsByAccount(self, account):
        """Check for reconciled splits in the specified account.

        Args:
            account: Account to search.
        """

    @bind_gnucash_method("xaccTransHasSplitsInState")
    def HasSplitsInState(self, state):
        """Check whether any split has the specified reconciliation state.

        Args:
            state: Split reconciliation code (for example y for reconciled, c
                for cleared, n for not cleared).
        """

    @bind_gnucash_method("xaccTransHasSplitsInStateByAccount")
    def HasSplitsInStateByAccount(self, state, account):
        """Check for splits in a given reconciliation state and account.

        Args:
            state: Split reconciliation code (for example y for reconciled, c
                for cleared, n for not cleared).
            account: Account to search.
        """

    @bind_gnucash_method("xaccTransGetAccountValue")
    def GetAccountValue(self, account):
        """Return the sum of split values in the transaction currency as a
        GncNumeric.

        Args:
            account: Account whose splits should be included.
        """

    @bind_gnucash_method("xaccTransGetAccountAmount")
    def GetAccountAmount(self, account):
        """Return the sum of split amounts in the account commodity as a
        GncNumeric.

        Args:
            account: Account whose splits should be included.
        """

    @bind_gnucash_method("xaccTransGetAccountBalance")
    def GetAccountBalance(self, account):
        """Return the account balance following its last split in this
        transaction.

        Args:
            account: Account for which to retrieve the balance.
        """

    @bind_gnucash_method("xaccTransGetAccountConvRate")
    def GetAccountConvRate(self, account):
        """Return the conversion rate from transaction currency to account
        commodity.

        Args:
            account: Target Account, or None to obtain a rate of one.
        """

    @bind_gnucash_method("xaccTransGetImbalanceValue")
    def GetImbalanceValue(self):
        """Return the sum of split values in the transaction currency as a
        GncNumeric.
        """

    @bind_gnucash_method("xaccTransGetImbalance")
    def GetImbalance(self):
        """Return commodity imbalances as a list of (GncCommodity, GncNumeric)
        pairs.
        """

    @bind_gnucash_method("xaccTransIsBalanced")
    def IsBalanced(self):
        """Return whether the transaction is balanced, accounting for trading-
        account settings.
        """

    @bind_gnucash_method("xaccTransUseTradingAccounts")
    def UseTradingAccounts(self):
        """Return whether the transaction uses trading accounts."""

    @bind_gnucash_method("xaccTransRecordPrice")
    def RecordPrice(self, source):
        """Record prices derived from transaction splits in the book price
        database.

        Args:
            source: PriceSource indicating the origin and priority of the
                price.
        """

    @bind_gnucash_method("xaccTransScrubGains")
    def ScrubGains(self, gain_acc):
        """Repair lot assignments and recompute inconsistent capital gains or
        losses.

        Args:
            gain_acc: Account to use for capital gains or losses.
        """

    @bind_gnucash_method("xaccTransVoid")
    def Void(self, reason):
        """Void the transaction and zero out its split amounts and values.

        Args:
            reason: Text explaining why the transaction is voided.
        """

    @bind_gnucash_method("xaccTransUnvoid")
    def Unvoid(self):
        """Restore a voided transaction to its previous state."""

    @bind_gnucash_method("xaccTransGetVoidStatus")
    def GetVoidStatus(self):
        """Return whether the transaction is voided."""

    @bind_gnucash_method("xaccTransGetVoidReason")
    def GetVoidReason(self):
        """Return the recorded reason for voiding the transaction."""

    @bind_gnucash_method("xaccTransGetVoidTime")
    def GetVoidTime(self):
        """Return when the transaction was voided."""

    @bind_gnucash_method("xaccTransReverse")
    def Reverse(self):
        """Create a new transaction reversing the amounts and values of this
        one.
        """

    @bind_gnucash_method("xaccTransGetReversedBy")
    def GetReversedBy(self):
        """Return the reversing Transaction, or None if there is no linked
        reversal.
        """

    def GetNthSplit(self, n):
        return self.GetSplitList().pop(n)

    def GetInvoiceFromTxn(self):
        from gnucash.gnucash_business import Invoice
        return self.do_lookup_create_oo_instance(
            gncInvoiceGetInvoiceFromTxn, Invoice )

    def __eq__(self, other):
        return self.Equal(other, True, False, False, False)

def decorate_monetary_list_returning_function(orig_function):
    def new_function(self, *args):
        """decorate function that returns list of gnc_monetary to return tuples of GncCommodity and GncNumeric

        Args:
            *args: Variable length argument list. Will get passed to orig_function

        Returns:
            array of tuples: (GncCommodity, GncNumeric)

        ToDo:
            Maybe this function should better reside in module function_class (?)"""
        # warning, item.commodity has been shown to be None
        # when the transaction doesn't have a currency
        return [(GncCommodity(instance=item.commodity),
                 GncNumeric(instance=item.value))
                for item in orig_function(self, *args) ]
    return new_function

class Split(GnuCashCoreClass):
    """A GnuCash Split

    The most basic representation of a movement of currency from one account to
    another.
    """
    _new_instance = 'xaccMallocSplit'

    def __eq__(self, other):
        return self.Equal(other, True, False, False)

class Account(GnuCashCoreClass):
    """A GnuCash Account.

    A fundamental entity in accounting, an Account provides representation
    for a financial object, such as a ACCT_TYPE_BANK account, an
    ACCT_TYPE_ASSET (like a building),
    a ACCT_TYPE_LIABILITY (such as a bank loan), a summary of some type of
    ACCT_TYPE_EXPENSE, or a summary of some source of ACCT_TYPE_INCOME .

    The words in upper case are the constants that GnuCash and this library uses
    to describe account type. Here is the full list:
    ACCT_TYPE_ASSET, ACCT_TYPE_BANK, ACCT_TYPE_CASH, ACCT_TYPE_CHECKING, \
    ACCT_TYPE_CREDIT, ACCT_TYPE_EQUITY, ACCT_TYPE_EXPENSE, ACCT_TYPE_INCOME, \
    ACCT_TYPE_LIABILITY, ACCT_TYPE_MUTUAL, ACCT_TYPE_PAYABLE, \
    ACCT_TYPE_RECEIVABLE, ACCT_TYPE_STOCK, ACCT_TYPE_ROOT, ACCT_TYPE_TRADING

    These are not strings, they are attributes you can import from this
    module
    """
    _new_instance = 'xaccMallocAccount'

class GUID(GnuCashCoreClass):
    _new_instance = 'guid_new_return'

# Session
Session.add_constructor_and_methods_with_prefix('qof_session_', 'new')

def one_arg_default_none(function):
    return default_arguments_decorator(function, None, None)
Session.decorate_functions(one_arg_default_none, "load", "save")

Session.decorate_functions( Session.raise_backend_errors_after_call,
                            "begin", "load", "save", "end")
Session.decorate_method(default_arguments_decorator, "begin", None, mode=SessionOpenMode.SESSION_NORMAL_OPEN)
Session.decorate_functions(deprecated_args_session_begin, "begin")

Session.get_book = method_function_returns_instance(
    Session.get_book, Book )

Session.book = property( Session.get_book )

# import all of the session backend error codes into this module
this_module_dict = globals()
for error_name, error_value, error_name_after_prefix in \
    extract_attributes_with_prefix(gnucash_core_c, 'ERR_'):
    this_module_dict[ error_name ] = error_value

#backend error codes used for reverse lookup
backend_error_dict = {}
for error_name, error_value, error_name_after_prefix in \
    extract_attributes_with_prefix(gnucash_core_c, 'ERR_'):
    backend_error_dict[ error_value ] = error_name

# GncNumeric denominator computation schemes
# Used for the denom argument in arithmetic functions like GncNumeric.add
from gnucash.gnucash_core_c import GNC_DENOM_AUTO

# GncNumeric rounding instructions
# used for the how argument in arithmetic functions like GncNumeric.add
from gnucash.gnucash_core_c import \
    GNC_HOW_RND_FLOOR, GNC_HOW_RND_CEIL, GNC_HOW_RND_TRUNC, \
    GNC_HOW_RND_PROMOTE, GNC_HOW_RND_ROUND_HALF_DOWN, \
    GNC_HOW_RND_ROUND_HALF_UP, GNC_HOW_RND_ROUND, GNC_HOW_RND_NEVER

# GncNumeric denominator types
# used for the how argument in arithmetic functions like GncNumeric.add
from gnucash.gnucash_core_c import \
    GNC_HOW_DENOM_EXACT, GNC_HOW_DENOM_REDUCE, GNC_HOW_DENOM_LCD, \
    GNC_HOW_DENOM_FIXED, GNC_HOW_DENOM_SIGFIG

# import account types
from gnucash.gnucash_core_c import \
    ACCT_TYPE_ASSET, ACCT_TYPE_BANK, ACCT_TYPE_CASH, ACCT_TYPE_CHECKING, \
    ACCT_TYPE_CREDIT, ACCT_TYPE_EQUITY, ACCT_TYPE_EXPENSE, ACCT_TYPE_INCOME, \
    ACCT_TYPE_LIABILITY, ACCT_TYPE_MUTUAL, ACCT_TYPE_PAYABLE, \
    ACCT_TYPE_RECEIVABLE, ACCT_TYPE_STOCK, ACCT_TYPE_ROOT, ACCT_TYPE_TRADING

#Book
Book.add_constructor_and_methods_with_prefix('qof_book_', 'new')
Book.add_method('qof_book_increment_and_format_counter', 'increment_and_format_counter')

#Functions that return Account
Book.get_root_account = method_function_returns_instance(
    Book.get_root_account, Account )
#Functions that return GncCommodityTable
Book.get_table = method_function_returns_instance(
    Book.get_table, GncCommodityTable )
#Functions that return GNCPriceDB
Book.get_price_db = method_function_returns_instance(
    Book.get_price_db, GncPriceDB)

# GncNumeric
GncNumeric.add_constructor_and_methods_with_prefix('gnc_numeric_', 'create')

gncnumeric_dict =   {
                        'same' : GncNumeric,
                        'add' : GncNumeric,
                        'sub' : GncNumeric,
                        'mul' : GncNumeric,
                        'div' : GncNumeric,
                        'neg' : GncNumeric,
                        'abs' : GncNumeric,
                        'add_fixed' : GncNumeric,
                        'sub_fixed' : GncNumeric,
                        'convert' : GncNumeric,
                        'reduce' : GncNumeric,
                        'invert' : GncNumeric
                    }
methods_return_instance(GncNumeric, gncnumeric_dict)

# GncCommodity
GncCommodity.add_constructor_and_methods_with_prefix('gnc_commodity_', 'new')
gnc_commodity_dict = {
                        'clone': GncCommodity,
                        'obtain_twin': GncCommodity,
                        'get_namespace_ds': GncCommodityNamespace,
                     }
methods_return_instance(GncCommodity, gnc_commodity_dict)

# GncPrice (deferred until after GncCommodity is defined)
gnc_price_dict = {
                    'get_commodity': GncCommodity,
                    'get_currency': GncCommodity,
                    'clone': GncPrice,
                    'get_value': GncNumeric,
                 }
methods_return_instance(GncPrice, gnc_price_dict)

# GncCommodityTable
GncCommodityTable.add_methods_with_prefix('gnc_commodity_table_')
commoditytable_dict =   {
                            'lookup' : GncCommodity,
                            'lookup_unique' : GncCommodity,
                            'find_full' : GncCommodity,
                            'insert' : GncCommodity,
                            'add_namespace': GncCommodityNamespace,
                            'find_namespace': GncCommodityNamespace,
                        }
methods_return_instance(GncCommodityTable, commoditytable_dict)

methods_return_instance_lists(
    GncCommodityTable, { 'get_namespaces_list': GncCommodityNamespace,
                         'get_commodities': GncCommodity,
                         'get_quotable_commodities': GncCommodity,

                       } )
setattr(GncCommodityTable, 'get_namespaces', getattr(GncCommodityTable, '_get_namespaces_py'))

# GncCommodityNamespace
GncCommodityNamespace.add_methods_with_prefix('gnc_commodity_namespace_')
GncCommodityNamespace.get_commodity_list = \
    method_function_returns_instance_list(
    GncCommodityNamespace.get_commodity_list, GncCommodity )

# GncLot
GncLot.add_constructor_and_methods_with_prefix('gnc_lot_', 'new')

gnclot_dict =   {
                    'get_account' : Account,
                    'get_book' : Book,
                    'get_earliest_split' : Split,
                    'get_latest_split' : Split,
                    'get_balance' : GncNumeric,
                    'lookup' : GncLot,
                    'make_default' : GncLot
                }
methods_return_instance(GncLot, gnclot_dict)
methods_return_instance_lists(
    GncLot, { 'get_split_list': Split,
            })

# Transaction
Transaction.add_methods_with_prefix('xaccTrans')
Transaction.add_method('gncTransGetGUID', 'GetGUID')

Transaction.add_method('xaccTransGetDescription', 'GetDescription')
Transaction.add_method('xaccTransDestroy', 'Destroy')

trans_dict =    {
                    'GetSplit': Split,
                    'FindSplitByAccount': Split,
                    'Clone': Transaction,
                    'Reverse': Transaction,
                    'GetReversedBy': Transaction,
                    'GetImbalanceValue': GncNumeric,
                    'GetAccountValue': GncNumeric,
                    'GetAccountAmount': GncNumeric,
                    'GetAccountConvRate': GncNumeric,
                    'GetAccountBalance': GncNumeric,
                    'GetCurrency': GncCommodity,
                    'GetGUID': GUID
                }

methods_return_instance(Transaction, trans_dict)
methods_return_instance_lists(
    Transaction, { 'GetSplitList': Split,
                       })
Transaction.decorate_functions(
    decorate_monetary_list_returning_function, 'GetImbalance')

# Split
Split.add_methods_with_prefix('xaccSplit')
Split.add_method('gncSplitGetGUID', 'GetGUID')
Split.add_method('xaccSplitDestroy', 'Destroy')

split_dict =    {
                    'GetBook': Book,
                    'GetAccount': Account,
                    'GetParent': Transaction,
                    'Lookup': Split,
                    'GetOtherSplit': Split,
                    'GetAmount': GncNumeric,
                    'GetValue': GncNumeric,
                    'GetSharePrice': GncNumeric,
                    'ConvertAmount': GncNumeric,
                    'GetBaseValue': GncNumeric,
                    'GetBalance': GncNumeric,
                    'GetClearedBalance': GncNumeric,
                    'GetReconciledBalance': GncNumeric,
                    'VoidFormerAmount': GncNumeric,
                    'VoidFormerValue': GncNumeric,
                    'GetNoclosingBalance': GncNumeric,
                    'GetCapGains': GncNumeric,
                    'GetGUID': GUID
                }
methods_return_instance(Split, split_dict)

Split.account = property( Split.GetAccount, Split.SetAccount )
Split.parent = property( Split.GetParent, Split.SetParent )

# Account
Account.add_methods_with_prefix('xaccAccount')
Account.add_methods_with_prefix('gnc_account_')
Account.add_method('gncAccountGetGUID', 'GetGUID')
Account.add_method('xaccAccountGetPlaceholder', 'GetPlaceholder')

account_dict =  {
                    'get_book' : Book,
                    'Lookup' : Account,
                    'get_parent' : Account,
                    'get_root' : Account,
                    'nth_child' : Account,
                    'lookup_by_code' : Account,
                    'lookup_by_name' : Account,
                    'lookup_by_full_name' : Account,
                    'FindTransByDesc' : Transaction,
                    'FindSplitByDesc' : Split,
                    'GetBalance' : GncNumeric,
                    'GetClearedBalance' : GncNumeric,
                    'GetReconciledBalance' : GncNumeric,
                    'GetPresentBalance' : GncNumeric,
                    'GetProjectedMinimumBalance' : GncNumeric,
                    'GetBalanceAsOfDate' : GncNumeric,
                    'ConvertBalanceToCurrency' : GncNumeric,
                    'ConvertBalanceToCurrencyAsOfDate' : GncNumeric,
                    'GetBalanceInCurrency' : GncNumeric,
                    'GetClearedBalanceInCurrency' : GncNumeric,
                    'GetReconciledBalanceInCurrency' : GncNumeric,
                    'GetPresentBalanceInCurrency' : GncNumeric,
                    'GetProjectedMinimumBalanceInCurrency' : GncNumeric,
                    'GetBalanceAsOfDateInCurrency' : GncNumeric,
                    'GetBalanceChangeForPeriod' : GncNumeric,
                    'GetCommodity' : GncCommodity,
                    'get_currency_or_parent' : GncCommodity,
                    'GetGUID': GUID
                }
methods_return_instance(Account, account_dict)
methods_return_instance_lists(
    Account, { 'GetSplitList': Split,
               'GetLotList': GncLot,
               'get_children': Account,
               'get_children_sorted': Account,
               'get_descendants': Account,
               'get_descendants_sorted': Account
                       })
Account.name = property( Account.GetName, Account.SetName )

#GUID
GUID.add_methods_with_prefix('guid_')
GUID.add_method('xaccAccountLookup', 'AccountLookup')
GUID.add_method('xaccTransLookup', 'TransLookup')
GUID.add_method('xaccSplitLookup', 'SplitLookup')

## define addition methods for GUID object - do we need these
GUID.add_method('guid_to_string', 'to_string')
#GUID.add_method('string_to_guid', 'string_to_guid')

guid_dict = {
                'copy' : GUID,
                'TransLookup': Transaction,
                'AccountLookup': Account,
                'SplitLookup': Split
            }
methods_return_instance(GUID, guid_dict)

#GUIDString
class GUIDString(GnuCashCoreClass):
    pass

GUIDString.add_constructor_and_methods_with_prefix('string_', 'to_guid')

#Query
from gnucash.gnucash_core_c import \
    QOF_QUERY_AND, \
    QOF_QUERY_OR, \
    QOF_QUERY_NAND, \
    QOF_QUERY_NOR, \
    QOF_QUERY_XOR

from gnucash.gnucash_core_c import \
    QOF_STRING_MATCH_NORMAL, \
    QOF_STRING_MATCH_CASEINSENSITIVE

from gnucash.gnucash_core_c import \
    QOF_COMPARE_LT, \
    QOF_COMPARE_LTE, \
    QOF_COMPARE_EQUAL, \
    QOF_COMPARE_GT, \
    QOF_COMPARE_GTE, \
    QOF_COMPARE_NEQ, \
    QOF_COMPARE_CONTAINS, \
    QOF_COMPARE_NCONTAINS

from gnucash.gnucash_core_c import \
    QOF_DATE_MATCH_NORMAL, \
    QOF_DATE_MATCH_DAY

from gnucash.gnucash_core_c import \
    QOF_NUMERIC_MATCH_DEBIT, \
    QOF_NUMERIC_MATCH_CREDIT, \
    QOF_NUMERIC_MATCH_ANY

from gnucash.gnucash_core_c import \
    QOF_GUID_MATCH_ANY, \
    QOF_GUID_MATCH_NONE, \
    QOF_GUID_MATCH_NULL, \
    QOF_GUID_MATCH_ALL, \
    QOF_GUID_MATCH_LIST_ANY

from gnucash.gnucash_core_c import \
    QOF_CHAR_MATCH_ANY, \
    QOF_CHAR_MATCH_NONE

from gnucash.gnucash_core_c import \
    INVOICE_TYPE

from gnucash.gnucash_core_c import \
    INVOICE_IS_PAID

class Query(GnuCashCoreClass):

    def search_for(self, obj_type):
        """Set search_for to obj_type

        calls qof_query_search_for. Buffers search string for queries lifetime.
        @see https://bugs.gnucash.org/show_bug.cgi?id=796137"""
        self.__search_for_buf = obj_type
        self._search_for(self.__search_for_buf)

Query.add_constructor_and_methods_with_prefix('qof_query_', 'create', exclude=["qof_query_search_for"])

Query.add_method('qof_query_set_book', 'set_book')
Query.add_method('qof_query_search_for', '_search_for')
Query.add_method('qof_query_run', 'run')
Query.add_method('qof_query_add_term', 'add_term')
Query.add_method('qof_query_add_boolean_match', 'add_boolean_match')
Query.add_method('qof_query_add_guid_list_match', 'add_guid_list_match')
Query.add_method('qof_query_add_guid_match', 'add_guid_match')
Query.add_method('qof_query_destroy', 'destroy')

class QueryStringPredicate(GnuCashCoreClass):
    pass

QueryStringPredicate.add_constructor_and_methods_with_prefix(
    'qof_query_','string_predicate')

class QueryBooleanPredicate(GnuCashCoreClass):
    pass

QueryBooleanPredicate.add_constructor_and_methods_with_prefix(
    'qof_query_', 'boolean_predicate')

class QueryInt32Predicate(GnuCashCoreClass):
    pass

QueryInt32Predicate.add_constructor_and_methods_with_prefix(
    'qof_query_', 'int32_predicate')

class QueryDatePredicate(GnuCashCoreClass):
    pass

QueryDatePredicate.add_constructor_and_methods_with_prefix(
    'qof_query_', 'date_predicate', exclude=["qof_query_date_predicate_get_date"])
QueryDatePredicate.add_method('qof_query_date_predicate_get_date', 'get_date')

class QueryGuidPredicate(GnuCashCoreClass):
    pass

QueryGuidPredicate.add_constructor_and_methods_with_prefix(
    'qof_query_', 'guid_predicate')

class QueryNumericPredicate(GnuCashCoreClass):
    pass

QueryNumericPredicate.add_constructor_and_methods_with_prefix(
    'qof_query_', 'numeric_predicate')
