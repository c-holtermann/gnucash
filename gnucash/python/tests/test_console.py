"""Tests for console stream restoration and GTK integration."""

from pathlib import Path
import sys
import re
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, Gdk, GLib
except (ImportError, ValueError):
    # GnuCash Python bindings may be built without the GTK Python bindings.
    Gtk = None

if Gtk is not None:
    from pycons.console import Console, ConsoleOut


@unittest.skipIf(Gtk is None, 'PyGObject GTK3 is unavailable')
class StreamTests(unittest.TestCase):
    def test_restore_streams_after_unexpected_error(self):
        originals = sys.stdout, sys.stderr, sys.stdin
        console = SimpleNamespace(
            executing=False, do_quit=False,
            stdout=object(), stderr=object(), stdin=object(),
            view=SimpleNamespace(scroll_mark_onscreen=lambda mark: None),
            buffer=SimpleNamespace(get_insert=lambda: None),
        )

        def fail(widget):
            if (sys.stdout, sys.stderr, sys.stdin) != (widget.stdout, widget.stderr, widget.stdin):
                raise AssertionError('Python streams were not redirected')
            raise RuntimeError('test error')

        console.shell = SimpleNamespace(eval=fail)
        with self.assertRaisesRegex(RuntimeError, 'test error'):
            Console.execute(console)
        self.assertEqual((sys.stdout, sys.stderr, sys.stdin), originals)
        self.assertFalse(console.executing)

    def test_write_and_readonly_prompt_without_display(self):
        buffer = Gtk.TextBuffer()
        buffer.create_tag('output')
        buffer.create_tag('readonly', editable=False)
        buffer.create_tag('0;31')
        buffer.create_mark('linestart', buffer.get_end_iter(), True)
        fake = SimpleNamespace(
            buffer=buffer,
            color_pat=re.compile(r'\x01?\x1b\[(.*?)m\x02?'),
            view=SimpleNamespace(scroll_mark_onscreen=lambda mark: None),
            shell=SimpleNamespace(prompt='>>> '),
            history_reset=lambda: None,
        )
        fake.write = lambda text, style=None: Console.write(fake, text, style)
        Console.prompt(fake)
        self.assertFalse(buffer.get_start_iter().editable(True))
        self.assertTrue(buffer.get_end_iter().can_insert(True))
        self.assertTrue(buffer.insert_interactive(buffer.get_end_iter(), '42', -1, True))
        out = ConsoleOut(fake, 'output')
        output = '\n\x1b[0;31m42\x1b[0m\n'
        self.assertEqual(out.write(output), len(output))
        start, end = buffer.get_bounds()
        self.assertEqual(buffer.get_text(start, end, True), '>>> 42\n42\n')


@unittest.skipUnless(Gtk is not None and Gtk.init_check()[0], 'GTK display is unavailable')
class GtkTests(unittest.TestCase):
    def setUp(self):
        self.window = Gtk.Window()
        self.namespace = {}
        self.console = Console(user_global_ns=self.namespace)
        self.window.add(self.console)
        self.window.show_all()
        self.window.connect('delete-event', lambda *args: self.console.quit())

    def tearDown(self):
        if not self.console.destroyed:
            self.window.destroy()

    def enter(self, line):
        self.console.overwrite(line)
        self.console.execute()

    def contents(self):
        buffer = self.console.buffer
        return buffer.get_text(buffer.get_start_iter(), buffer.get_end_iter(), True)

    def test_prompt_editability_and_output(self):
        self.assertTrue(self.console.buffer.get_end_iter().can_insert(True))
        self.assertFalse(self.console.buffer.get_start_iter().editable(True))
        self.enter('x = 42')
        self.enter('print(x)')
        self.enter('1 / 0')
        self.assertEqual(self.namespace['x'], 42)
        self.assertIn('42\n', self.contents())
        self.assertIn('ZeroDivisionError', self.contents())
        self.assertTrue(self.contents().endswith(self.console.shell.primary_prompt))

    def test_pasted_block(self):
        self.enter('def hello(name):\n    return f"Hello {name}"\n\nhello("GnuCash")')
        self.assertIn("'Hello GnuCash'\n", self.contents())
        self.assertTrue(self.contents().endswith(self.console.shell.primary_prompt))

    def test_exit_destroys_only_console_window(self):
        self.enter('raise SystemExit')
        self.assertTrue(self.console.do_quit)
        self.assertTrue(self.console.destroyed)

    def test_input(self):
        def answer():
            self.console.overwrite('hello')
            event = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
            event.keyval = Gdk.KEY_Return
            self.console.key_press_event(self.console.view, event)
            return False

        GLib.idle_add(answer)
        self.enter("answer = input('Question: ')")
        self.assertEqual(self.namespace['answer'], 'hello')
        self.assertFalse(self.console.executing)

    def test_history(self):
        self.console.history_add('first')
        self.console.history_add('second')
        self.console.overwrite('draft')
        self.assertEqual(self.console.history_prev(), 'second')
        self.assertEqual(self.console.history_prev(), 'first')
        self.assertEqual(self.console.history_next(), 'second')
        self.assertEqual(self.console.history_next(), 'draft')


if __name__ == '__main__':
    unittest.main()
