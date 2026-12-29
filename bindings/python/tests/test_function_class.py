# test cases for function_class.py
#
# @date 2020-06-18
# @author Christoph Holtermann <mail@c-holtermann.net>

import sys
from unittest import TestCase, main
from gnucash.function_class import ClassFromFunctions, default_arguments_decorator


class Instance:
    """instance class for ClassFromFunction tests"""

    pass


def prefix_new_function():
    """new function for ClassFromFunction tests
    
    returns instance of Instance class"""
    return Instance()


def prefix_test_function(self):
    """test function for ClassFromFunction tests"""
    return True


def prefix_test_function_return_args(self, *args, **kargs):
    return self, args, kargs


b_default = "b default value"


def prefix_test_function_return_arg_karg(self, a, b=b_default):
    return {"self": self, "a": a, "b": b}


def other_function(self, arg=None):
    return self, arg


class TestClass(ClassFromFunctions):
    _module = sys.modules[__name__]

    pass


class TestFunctionClass(TestCase):
    def test_merge_docstrings(self):
        from gnucash.function_class import _merge_docstrings

        self.assertIsNone(_merge_docstrings(None, None))
        self.assertEqual(_merge_docstrings("First.", None), "First.")
        self.assertEqual(_merge_docstrings(None, "Second."), "Second.")
        merged = "First.\n\nSecond."
        self.assertEqual(_merge_docstrings("First.", "Second."), merged)
        self.assertEqual(_merge_docstrings("First.", "First."), "First.")
        self.assertEqual(_merge_docstrings(merged, "Second."), merged)
        self.assertEqual(_merge_docstrings("First.\n    Detail.", "Second."),
                         "First.\nDetail.\n\nSecond.")

    def test_session_and_transaction_method_metadata(self):
        from inspect import cleandoc, signature
        from gnucash.gnucash_core import Session, SessionOpenMode, Transaction

        session_methods = (
            "begin", "load", "save", "safe_save", "end", "destroy", "get_book",
            "get_backend", "get_url", "get_file_path", "get_error",
            "get_error_message", "pop_error", "ensure_all_data_loaded",
            "events_pending", "process_events", "save_in_progress",
            "swap_data", "export",
        )
        transaction_methods = (
            "BeginEdit", "CommitEdit", "RollbackEdit", "IsOpen", "Destroy",
            "Clone", "CloneNoKvp", "CopyToClipBoard", "CopyOnto",
            "CopyFromClipBoard", "Equal", "Order", "Order_num_action",
            "GetGUID", "GetNum", "SetNum", "GetDescription", "SetDescription",
            "GetNotes", "SetNotes", "GetDocLink", "SetDocLink", "GetTxnType",
            "SetTxnType", "GetIsClosingTxn", "SetIsClosingTxn", "GetReadOnly",
            "SetReadOnly", "ClearReadOnly", "IsReadonlyByPostedDate",
            "GetCurrency", "SetCurrency", "GetDate", "RetDatePosted",
            "GetDatePostedGDate", "GetDateEntered", "RetDateEntered",
            "RetDateDue", "SetDate", "SetDatePostedGDate", "SetDatePostedSecs",
            "SetDatePostedSecsNormalized", "SetDateEnteredSecs", "SetDateDue",
            "CountSplits", "ClearSplits", "GetSplit", "GetSplitIndex",
            "GetSplitList", "StillHasSplit", "FindSplitByAccount",
            "SortSplits", "GetPaymentAcctSplitList",
            "GetFirstPaymentAcctSplit", "GetAPARAcctSplitList",
            "GetFirstAPARAcctSplit", "HasReconciledSplits",
            "HasReconciledSplitsByAccount", "HasSplitsInState",
            "HasSplitsInStateByAccount", "GetAccountValue", "GetAccountAmount",
            "GetAccountBalance", "GetAccountConvRate", "GetImbalanceValue",
            "GetImbalance", "IsBalanced", "UseTradingAccounts", "RecordPrice",
            "ScrubGains", "Void", "Unvoid", "GetVoidStatus", "GetVoidReason",
            "GetVoidTime", "Reverse", "GetReversedBy",
        )
        for cls, names in ((Session, session_methods),
                           (Transaction, transaction_methods)):
            for name in names:
                with self.subTest(cls=cls.__name__, method=name):
                    method = getattr(cls, name)
                    declared = getattr(cls, f"_declared_method_{name}")
                    self.assertIsNot(method, declared)
                    self.assertEqual(signature(method), signature(declared))
                    self.assertNotEqual(signature(method),
                                        method._generated_signature)
                    self.assertIn(cleandoc(declared.__doc__),
                                  cleandoc(method.__doc__))
                    self.assertTrue(hasattr(method, "_generated_docstring"))

        self.assertEqual(str(signature(Transaction.SetDate)),
                         "(self, day, mon, year)")
        self.assertEqual(str(signature(Session.load)),
                         "(self, percentage_func=None)")
        self.assertEqual(str(signature(Session.save)),
                         "(self, percentage_func=None)")
        self.assertEqual(signature(Session.begin).parameters["mode"].default,
                         SessionOpenMode.SESSION_NORMAL_OPEN)
        self.assertIn("Args:", Transaction.SetDate.__doc__)

    def test_explicit_binding_options(self):
        from inspect import signature
        from gnucash.function_class import bind_gnucash_method

        for doc in (False, True):
            for use_signature in (False, True):
                with self.subTest(doc=doc, signature=use_signature):
                    class Documented(ClassFromFunctions):
                        _module = sys.modules[__name__]

                        @bind_gnucash_method("other_function", doc=doc,
                                             signature=use_signature)
                        def example(self, arg=None):
                            """Example documentation."""

                    method = Documented.example
                    declared = Documented._declared_method_example
                    expected = (signature(declared) if use_signature
                                else method._generated_signature)
                    self.assertEqual(signature(method), expected)
                    self.assertEqual("Example documentation." in method.__doc__, doc)

        class Plain(ClassFromFunctions):
            _module = sys.modules[__name__]

            def example(self, arg=None):
                """An ordinary method."""

        self.assertEqual(Plain.example.__doc__, "An ordinary method.")
        Plain.add_method("other_function", "example")
        self.assertNotIn("_declared_method_example", vars(Plain))

        from gnucash.function_class import method_function_returns_instance
        result_wrapper = method_function_returns_instance(Documented.example,
                                                          Documented)
        Documented.example = result_wrapper
        self.assertIs(Documented.add_method("other_function", "example"),
                      result_wrapper)
        with self.assertRaises(ValueError):
            Documented.add_method("different_native_function", "example")

        with self.assertRaises(AttributeError):
            class Missing(ClassFromFunctions):
                _module = sys.modules[__name__]

                @bind_gnucash_method("nonexistent_binding_function")
                def example(self):
                    """Missing native function."""

    def test_optional_native_binding(self):
        from inspect import signature
        from types import SimpleNamespace
        from gnucash.function_class import bind_gnucash_method

        native = SimpleNamespace()

        class Documented(ClassFromFunctions):
            _module = native

            @bind_gnucash_method("missing_function", required=False)
            def example(self, value):
                """Example with an optional native function."""

        method = Documented.example
        self.assertIn("Example with an optional native function.", method.__doc__)
        self.assertEqual(str(signature(method)), "(self, value)")
        self.assertIs(Documented.add_method("missing_function", "example"), method)
        instance = Instance()
        obj = Documented(instance=instance)
        with self.assertRaises(AttributeError):
            obj.example(42)

        # Optional bindings work normally when the native function is present.
        native.missing_function = lambda raw, value: (raw, value)
        self.assertEqual(obj.example(42), (instance, 42))

    def test_direct_doxygen_docstrings(self):
        from inspect import signature
        from gnucash.function_class import doxygen_docstring

        @doxygen_docstring
        class Documented:
            """!A class.

            @note Class detail.
            """

            @doxygen_docstring
            def example(self, value):
                """!Example.

                @param value A value.
                @return The value.
                """
                return value

            @staticmethod
            @doxygen_docstring
            def static_example():
                """!@return A value."""
                return 42

        class Subclass(Documented):
            """!A subclass."""

        self.assertIn("@note", Documented._doxygen_docstring)
        self.assertEqual(Documented.__doc__, "A class.\n\nNote: Class detail.")
        self.assertIn("@param value", Documented.example._doxygen_docstring)
        self.assertEqual(Documented.example.__doc__,
                         "Example.\n\nArgs:\n    value: A value.\n\nReturns:\n    The value.")
        self.assertEqual(Documented().example(42), 42)
        self.assertEqual(str(signature(Documented.example)), "(self, value)")
        self.assertEqual(Documented.static_example.__doc__, "Returns:\n    A value.")
        self.assertEqual(Documented.static_example(), 42)
        original = Documented.example._doxygen_docstring
        self.assertIs(doxygen_docstring(Documented.example), Documented.example)
        self.assertEqual(Documented.example._doxygen_docstring, original)
        self.assertEqual(doxygen_docstring(Subclass).__doc__, "A subclass.")
        self.assertEqual(Subclass._doxygen_docstring, "!A subclass.")

    def test_dynamic_optional_doxygen_translation(self):
        from inspect import cleandoc, signature
        from gnucash.function_class import bind_gnucash_method, doxygen_docstring

        for doc in (True, False):
            for translate in (True, False):
                with self.subTest(doc=doc, translate=translate):
                    class Documented(ClassFromFunctions):
                        _module = sys.modules[__name__]

                        @bind_gnucash_method("other_function", doc=doc,
                                             translate_docstring=translate)
                        def example(self, arg=None):
                            """!Example.

                            @param arg The argument.
                            """

                    method = Documented.example
                    declared = Documented._declared_method_example
                    self.assertIn("@param arg", declared.__doc__)
                    self.assertIn("@param self", method._generated_docstring)
                    self.assertEqual("@param arg" in method.__doc__, doc and not translate)
                    self.assertEqual("arg: The argument." in method.__doc__, doc and translate)
                    self.assertEqual("@param self" in method.__doc__, not translate)
                    self.assertEqual(signature(method), signature(declared))
                    instance = Instance()
                    self.assertEqual(Documented(instance=instance).example(42), (instance, 42))
                    self.assertEqual(method.__doc__.splitlines().count("-" * 72),
                                     2 if doc else 0)

        class Stacked(ClassFromFunctions):
            _module = sys.modules[__name__]

            @bind_gnucash_method("other_function", translate_docstring=False)
            @doxygen_docstring
            def example(self, arg=None):
                """!Example.

                @param arg The argument.
                """

        self.assertIn(cleandoc(Stacked._declared_method_example._doxygen_docstring),
                      Stacked.example.__doc__)

    def test_doxygen_to_python_docstring(self):
        from gnucash.function_class import (
            _binding_docstring, doxygen_to_python_docstring,
        )

        source = """!Set the root account.

        @param account The root @ref Account.
        @param[in] flags Control flags.
            Further detail.
        @return See @ref Result "the result".
        @see @ref Book::get_root_account "get_root_account"
        """
        expected = ("Set the root account.\n\nArgs:\n"
                    "    account: The root Account.\n"
                    "    flags: [in] Control flags.\n"
                    "        Further detail.\n\nReturns:\n"
                    "    See the result.\n\nSee also: get_root_account")
        self.assertEqual(doxygen_to_python_docstring(source), expected)
        self.assertEqual(doxygen_to_python_docstring("Plain @param text"),
                         "Plain @param text")
        self.assertEqual(_binding_docstring("Same", "Same", "func"), "Same")
        self.assertEqual(_binding_docstring(None, "Generated", "func"), "Generated")
        self.assertEqual(_binding_docstring("Declared", None, "func"), "Declared")
        self.assertIsNone(_binding_docstring(None, None, "func"))
        separator = "-" * 72
        self.assertEqual(
            _binding_docstring("Declared", "Generated", "func"),
            f"Declared\n\n{separator}\n"
            "Automatically generated wrapper documentation for func:\n"
            f"{separator}\n\nGenerated",
        )

    def test_doxygen_additional_sections(self):
        from gnucash.function_class import doxygen_to_python_docstring

        source = r"""!@brief Short description.
        @details Additional details with @b emphasis and @p value.
        @param[out] result The @ref Result "result object".
            @ref Result "Further detail".
        @return A status code.
            More about the status.
        @retval 0 Success.
        @retval -1 Failure.
            Further failure details.
        @exception ValueError Invalid input.
        \throws RuntimeError Backend failure.
            Further exception details.
        @note A note.
        @warning A warning.
        @attention Be careful.
        @deprecated Use @c replacement instead.
        @todo Document more.
        @par Ownership
        The caller owns the value.
        @see @link ::native_function() Native function @endlink
        @unknown Retain this command.
        """
        expected = (
            "Short description.\n\n"
            "Additional details with emphasis and value.\n\n"
            "Args:\n    result: [out] The result object.\n"
            "        Further detail.\n\n"
            "Returns:\n    A status code.\n    More about the status.\n\n"
            "Return values:\n    0: Success.\n    -1: Failure.\n"
            "        Further failure details.\n\n"
            "Raises:\n    ValueError: Invalid input.\n"
            "    RuntimeError: Backend failure.\n"
            "        Further exception details.\n\n"
            "Note: A note.\n\nWarning: A warning.\n\n"
            "Attention: Be careful.\n\nDeprecated: Use replacement instead.\n\n"
            "TODO: Document more.\n\nOwnership:\nThe caller owns the value.\n\n"
            "See also: Native function\n@unknown Retain this command."
        )
        self.assertEqual(doxygen_to_python_docstring(source), expected)

    def test_doxygen_literal_code_and_references(self):
        from gnucash.function_class import doxygen_to_python_docstring

        source = r"""!Example using @ref python::gnucash_core::Book "Book".
        @code{.py}
        if book:
            print("@param value")
            # @endverbatim is not a closing code marker.
        @endcode
        \verbatim
        @warning literal
        \endverbatim
        ```python
        @param value
        ```
        ~~~text
        @return literal
        ~~~
        Inline `@ref NotALink` and @code @param literal @endcode.
        @see @ref ::native_function() "native function"
        """
        expected = (
            "Example using Book.\n\n"
            "    if book:\n        print(\"@param value\")\n"
            "        # @endverbatim is not a closing code marker.\n\n"
            "    @warning literal\n\n"
            "```python\n@param value\n```\n"
            "~~~text\n@return literal\n~~~\n"
            "Inline `@ref NotALink` and @param literal.\n\n"
            "See also: native function"
        )
        self.assertEqual(doxygen_to_python_docstring(source), expected)

    def test_doxygen_unknown_commands_do_not_continue_sections(self):
        from gnucash.function_class import doxygen_to_python_docstring

        source = """!Description.
        @param value The value.
        @unknown @b explanation
        Unrelated text.
        """
        self.assertEqual(doxygen_to_python_docstring(source),
                         "Description.\n\nArgs:\n    value: The value.\n"
                         "@unknown explanation\nUnrelated text.")
        self.assertEqual(doxygen_to_python_docstring("@warning plain text"),
                         "@warning plain text")

    def test_add_method_metadata(self):
        from inspect import Parameter, signature
        from gnucash.function_class import (
            bind_gnucash_method, doxygen_to_python_docstring,
            method_function_returns_instance,
            method_function_returns_instance_list,
        )

        class Documented(ClassFromFunctions):
            _module = sys.modules[__name__]

            @bind_gnucash_method("other_function")
            def example(self, arg=None):
                """Example documentation."""

        declared = Documented._declared_method_example
        declared_signature = signature(declared)
        self.assertIs(Documented._declared_method_example, declared)
        self.assertEqual(declared.__name__, "_declared_method_example")
        self.assertEqual(declared.__qualname__,
                         f"{Documented.__qualname__}._declared_method_example")
        self.assertEqual(signature(Documented.example), declared_signature)

        generated_signature = Documented.example._generated_signature
        generated_docstring = Documented.example._generated_docstring
        self.assertEqual(
            tuple(p.kind for p in generated_signature.parameters.values()),
            (Parameter.POSITIONAL_OR_KEYWORD, Parameter.VAR_POSITIONAL,
             Parameter.VAR_KEYWORD),
        )
        self.assertNotEqual(generated_signature, declared_signature)
        self.assertEqual(declared.__doc__, "Example documentation.")
        wrapper_doc = Documented.example.__doc__
        separator = "-" * 72
        self.assertEqual(wrapper_doc,
                         declared.__doc__ + f"\n\n{separator}\n"
                         "Automatically generated wrapper documentation for "
                         f"other_function:\n{separator}\n\n" +
                         doxygen_to_python_docstring(generated_docstring))

        instance = Instance()
        wrapped = Documented(instance=instance)
        self.assertEqual(str(signature(wrapped.example)), "(arg=None)")
        self.assertEqual(wrapped.example(42), (instance, 42))

        # A repeated registration retains the original declaration and metadata.
        method = Documented.example
        self.assertIs(Documented.add_method("other_function", "example"), method)
        self.assertIs(Documented._declared_method_example, declared)
        self.assertEqual(Documented.example.__doc__, wrapper_doc)
        self.assertEqual(signature(Documented.example), declared_signature)
        self.assertEqual(Documented.example._generated_signature, generated_signature)
        self.assertEqual(Documented.example._generated_docstring, generated_docstring)
        self.assertEqual(wrapped.example(arg=42), (instance, 42))

        # Result wrappers must retain the declaration-based metadata too.
        for decorate in (method_function_returns_instance,
                         method_function_returns_instance_list):
            with self.subTest(decorator=decorate.__name__):
                decorated = decorate(Documented.example, Documented)
                self.assertEqual(signature(decorated), declared_signature)
                self.assertEqual(decorated.__doc__, wrapper_doc)
                self.assertEqual(decorated._generated_signature, generated_signature)
                self.assertEqual(decorated._generated_docstring, generated_docstring)

        # Ordinary dynamic methods do not acquire declaration metadata.
        Documented.add_method("other_function", "undocumented")
        self.assertNotIn("_declared_method_undocumented", vars(Documented))
        self.assertFalse(hasattr(Documented.undocumented, "_generated_signature"))
        self.assertFalse(hasattr(Documented.undocumented, "_generated_docstring"))
        self.assertFalse(hasattr(Documented.undocumented, "__signature__"))
        self.assertEqual(wrapped.undocumented(42), (instance, 42))

    def test_add_constructor_and_methods_with_prefix(self):
        TestClass.add_constructor_and_methods_with_prefix("prefix_", "new_function")
        self.TestClass = TestClass
        self.testClass = TestClass()
        self.assertIsInstance(self.testClass.instance, Instance)
        self.assertTrue(self.testClass.test_function())

    def test_add_method(self):
        """test if add_method adds method and if in case of FunctionClass
        Instance instances get returned instead of FunctionClass instances"""
        TestClass.add_method("other_function", "other_method")
        self.t = TestClass()
        obj, arg = self.t.other_method()
        self.assertIsInstance(obj, Instance)
        obj, arg = self.t.other_method(self.t)
        self.assertIsInstance(arg, Instance)
        obj, arg = self.t.other_method(arg=self.t)
        self.assertIsInstance(arg, Instance)

    def test_ya_add_method(self):
        """test if ya_add_method adds method and if in case of FunctionClass
        Instance instances get returned instead of FunctionClass instances
        with the exception of self (first) argument"""
        TestClass.ya_add_method("other_function", "other_method")
        self.t = TestClass()
        obj, arg = self.t.other_method()
        self.assertIsInstance(obj, TestClass)
        obj, arg = self.t.other_method(self.t)
        self.assertIsInstance(arg, Instance)
        obj, arg = self.t.other_method(arg=self.t)
        self.assertIsInstance(arg, Instance)

    def test_default_arguments_decorator(self):
        """test default_arguments_decorator()"""
        TestClass.backup_test_function_return_args = TestClass.test_function_return_args
        TestClass.backup_test_function_return_arg_karg = (
            TestClass.test_function_return_arg_karg
        )
        self.t = TestClass()

        arg1 = "arg1"
        arg2 = "arg2"
        arg3 = {"arg3": arg2}
        arg4 = 4
        TestClass.decorate_method(
            default_arguments_decorator, "test_function_return_args", arg1, arg2
        )
        self.assertEqual(
            self.t.test_function_return_args(), (self.t.instance, (arg2,), {})
        )  # default arg1 gets overwritten by class instances instance attribute
        self.assertEqual(
            self.t.test_function_return_args(arg3), (self.t.instance, (arg3,), {})
        )
        self.assertEqual(
            self.t.test_function_return_args(arg1, arg3),
            (self.t.instance, (arg1, arg3), {}),
        )
        self.assertEqual(
            self.t.test_function_return_args(arg1, arg3, arg4=arg4),
            (self.t.instance, (arg1, arg3), {"arg4": arg4}),
        )

        TestClass.test_function_return_args = TestClass.backup_test_function_return_args
        TestClass.decorate_method(
            default_arguments_decorator,
            "test_function_return_args",
            arg1,
            arg2,
            arg4=arg4,
        )
        self.assertEqual(
            self.t.test_function_return_args(),
            (self.t.instance, (arg2,), {"arg4": arg4}),
        )
        self.assertEqual(
            self.t.test_function_return_args(arg1, arg3, arg4=arg2),
            (self.t.instance, (arg1, arg3), {"arg4": arg2}),
        )

        with self.assertRaises(TypeError):
            # should fail because a is set both as a positional and as a keyword argument
            TestClass.decorate_method(
                default_arguments_decorator,
                "test_function_return_arg_karg",
                None,
                arg1,
                a=arg2,
                kargs_pos={"a": 1, "b": 2},
            )
        TestClass.decorate_method(
            default_arguments_decorator,
            "test_function_return_arg_karg",
            None,
            a=arg1,
            kargs_pos={"a": 1, "b": 2},
        )
        self.assertEqual(
            self.t.test_function_return_arg_karg(),
            {"self": self.t.instance, "a": arg1, "b": b_default},
        )

        TestClass.test_function_return_arg_karg = (
            TestClass.backup_test_function_return_arg_karg
        )
        TestClass.decorate_method(
            default_arguments_decorator,
            "test_function_return_arg_karg",
            None,
            arg1,
            kargs_pos={"a": 1, "b": 2},
        )
        self.assertEqual(
            self.t.test_function_return_arg_karg(),
            {"self": self.t.instance, "a": arg1, "b": b_default},
        )
        self.assertEqual(
            self.t.test_function_return_arg_karg(arg2),
            {"self": self.t.instance, "a": arg2, "b": b_default},
        )
        self.assertEqual(
            self.t.test_function_return_arg_karg(arg2, arg3),
            {"self": self.t.instance, "a": arg2, "b": arg3},
        )


if __name__ == "__main__":
    main()
