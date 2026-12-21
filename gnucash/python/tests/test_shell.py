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
