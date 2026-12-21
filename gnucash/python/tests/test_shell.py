"""Regression tests for the interpreter without a GTK display."""

import builtins
import contextlib
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pycons.shell import Shell


class FakeConsole:
    def __init__(self):
        self.line = ''
        self.do_quit = False
        self.output = []

    def last_line(self):
        return self.line

    def write(self, text):
        self.output.append(text)

    def prompt(self, style):
        self.output.append(style)

    def quit(self):
        self.do_quit = True


class ShellTests(unittest.TestCase):
    def setUp(self):
        self.namespace = {}
        self.shell = Shell(self.namespace)
        self.console = FakeConsole()
        self.output = io.StringIO()
        self.errors = io.StringIO()

    def enter(self, *lines):
        with contextlib.redirect_stdout(self.output), contextlib.redirect_stderr(self.errors):
            for line in lines:
                self.console.line = line
                self.shell.eval(self.console)

    def test_namespace_and_expressions(self):
        self.enter('value = 42', 'value')
        self.assertEqual(self.namespace['value'], 42)
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_multiline_function(self):
        self.enter('value = 40', 'def f():')
        self.assertEqual(self.shell.prompt, self.shell.continuation_prompt)
        self.enter('    return value + 2', '', 'f()')
        self.assertEqual(self.shell.prompt, self.shell.primary_prompt)
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_pasted_statements_display_expressions(self):
        self.enter('value = 40\nvalue\nvalue + 2\nprint("done")')
        self.assertEqual(self.output.getvalue(), '40\n42\ndone\n')
        self.assertEqual(self.shell.prompt, self.shell.primary_prompt)

    def test_pasted_function_followed_by_expression(self):
        self.enter('def hello(name):\n    return f"Hello {name}"\n\nhello("GnuCash")')
        self.assertEqual(self.output.getvalue(), "'Hello GnuCash'\n")
        self.assertEqual(self.shell.prompt, self.shell.primary_prompt)

    def test_incomplete_pasted_block_continues(self):
        self.enter('value = 42\ndef f():')
        self.assertEqual(self.shell.prompt, self.shell.continuation_prompt)
        self.enter('    return value')
        self.enter('f()')
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_paste_completes_existing_interactive_block(self):
        self.enter('def f():')
        self.enter('    return 42\n\nf()')
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_pasted_syntax_error_recovers_without_partial_execution(self):
        self.enter('value = 1\nif )')
        self.assertNotIn('value', self.namespace)
        self.assertIn('SyntaxError', self.errors.getvalue())
        self.enter('42')
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_paste_remembers_future_imports(self):
        self.enter('from __future__ import annotations\ndef f(x: Missing):\n    return x')
        self.enter('f.__annotations__')
        self.assertEqual(self.output.getvalue(), "{'x': 'Missing'}\n")
        self.enter('def g(y: Missing):', '    return y', '', 'g.__annotations__')
        self.assertIn("{'y': 'Missing'}", self.output.getvalue())

    def test_exit_in_paste_stops_execution(self):
        self.enter('x = 1\nraise SystemExit\nx = 2')
        self.assertTrue(self.console.do_quit)
        self.assertEqual(self.namespace['x'], 1)

    def test_host_exception_hook_is_not_called_and_is_restored(self):
        original = sys.excepthook
        calls = []
        hook = lambda *args: calls.append(args)
        try:
            sys.excepthook = hook
            self.enter('if )', '1 / 0')
            self.assertEqual(calls, [])
            self.assertIn('SyntaxError', self.errors.getvalue())
            self.assertIn('ZeroDivisionError', self.errors.getvalue())
            self.assertNotIn('codeop.py', self.errors.getvalue())
            self.assertIs(sys.excepthook, hook)
        finally:
            sys.excepthook = original

    def test_delimiters_in_strings_and_comments(self):
        self.enter("print('(') # unmatched delimiters }", '(1 +', '2)')
        self.assertEqual(self.output.getvalue(), '(\n3\n')
        self.assertEqual(self.shell.prompt, self.shell.primary_prompt)

    def test_syntax_and_runtime_errors_recover(self):
        self.enter('if )', '1 / 0', '6 * 7')
        self.assertIn('SyntaxError', self.errors.getvalue())
        self.assertIn('ZeroDivisionError', self.errors.getvalue())
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_completion_and_empty_namespace(self):
        self.enter('unique_name = 42')
        self.assertEqual(self.shell.complete('uniqu')[0], 'unique_name')
        self.assertEqual(self.shell.complete('x = ')[0], 'x = ')
        other = Shell()
        self.assertNotIn('unique_name', other.namespace())

    def test_separate_namespaces_are_combined(self):
        global_ns = {'a': 40}
        self.shell = Shell(global_ns, {'b': 2})
        self.enter('def f():', '    return a + b', '', 'f()')
        self.assertEqual(self.output.getvalue(), '42\n')
        self.assertIn('f', global_ns)

    def test_reset_incomplete_command(self):
        self.enter('def f():')
        self.shell.reset()
        self.enter('42')
        self.assertEqual(self.output.getvalue(), '42\n')

    def test_system_exit_closes_console(self):
        self.enter('raise SystemExit(1)')
        self.assertTrue(self.console.do_quit)
        self.assertEqual(self.shell.prompt, self.shell.primary_prompt)

    def test_preserve_host_displayhook_and_gettext(self):
        marker = object()
        gettext = lambda text: text
        original = getattr(builtins, '_', marker)
        hook = sys.displayhook
        try:
            builtins._ = gettext
            self.enter('42')
            self.assertIs(builtins._, gettext)
            self.assertIs(sys.displayhook, hook)
        finally:
            if original is marker:
                vars(builtins).pop('_', None)
            else:
                builtins._ = original


if __name__ == '__main__':
    unittest.main()
