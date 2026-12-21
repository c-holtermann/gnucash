#! /usr/bin/env python3
#
# Copyright (c) 2008, Nicolas Rougier
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright
#       notice, this list of conditions and the following disclaimer in the
#       documentation and/or other materials provided with the distribution.
#     * Neither the name of the University of California, Berkeley nor the
#       names of its contributors may be used to endorse or promote products
#       derived from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE AUTHOR AND CONTRIBUTORS ``AS IS'' AND ANY
# EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE AUTHOR AND CONTRIBUTORS BE LIABLE FOR ANY
# DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
# ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

import sys
import re
import io
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GObject
from gi.repository import Gtk
from gi.repository import Gdk
from gi.repository import Pango
import pycons.shell as shell

ansi_colors =  {'0;30': '#2E3436',
                '0;31': '#CC0000',
                '0;32': '#4E9A06',
                '0;33': '#C4A000',
                '0;34': '#3465A4',
                '0;35': '#75507B',
                '0;36': '#06989A',
                '0;37': '#D3D7CF',
                '1;30': '#555753',
                '1;31': '#EF2929',
                '1;32': '#8AE234',
                '1;33': '#FCE94F',
                '1;34': '#729FCF',
                '1;35': '#AD7FA8',
                '1;36': '#34E2E2',
                '1;37': '#EEEEEC'}

# ------------------------------------------------------------- class ConsoleOut
class ConsoleOut(io.TextIOBase):
    """Python output stream that writes to the console widget."""

    def __init__(self, console, style=None):
        self.console = console
        self.style = style

    @property
    def encoding(self):
        return 'utf-8'

    def writable(self):
        return True

    def write(self, text):
        self.console.write(text, self.style)
        return len(text)

    def close(self):
        # The stream belongs to the console; exit() must not close it.
        pass


# -------------------------------------------------------------- class ConsoleIn
class ConsoleIn(io.TextIOBase):
    """Input stream for Python's input() while the GTK loop is running."""

    def __init__(self, console):
        self.console = console

    @property
    def encoding(self):
        return 'utf-8'

    def readable(self):
        return True

    def readline(self, size=-1):
        console = self.console
        if console.do_quit:
            return ''
        console.input_mode = True
        console.input = ''
        console.input_interrupted = False
        buffer = console.buffer
        end = buffer.get_end_iter()
        buffer.place_cursor(end)
        buffer.move_mark(buffer.get_mark('linestart'), end)
        buffer.apply_tag_by_name('readonly', buffer.get_start_iter(), end)
        try:
            while console.input_mode and not console.do_quit:
                Gtk.main_iteration()
            if console.do_quit:
                return ''
            if console.input_interrupted:
                raise KeyboardInterrupt
            return console.input + '\n'
        finally:
            console.input_mode = False

    def close(self):
        pass


# ---------------------------------------------------------------- class Console
class Console (Gtk.ScrolledWindow):
    """ GTK python console """

    def __init__(self, argv=None, shelltype='python', banner=None,
                 filename=None, size=100, user_local_ns=None, user_global_ns=None):

        """ Console interface building + initialization"""

        if shelltype != "python":
            raise ValueError("Only the Python shell is supported")

        # GTK interface
        self.do_quit = False
        self.executing = False
        self.input_mode = False
        self.input = ""
        self.input_interrupted = False
        self.destroyed = False
        GObject.GObject.__init__(self)
        self.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.set_shadow_type (Gtk.ShadowType.NONE)
        self.set_border_width(0)
        self.view = Gtk.TextView()
        self.view.modify_font (Pango.FontDescription("Mono 10"))
        self.view.set_editable (True)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.view.set_left_margin(0)
        self.view.set_right_margin(0)
        self.buffer = self.view.get_buffer()
        self.buffer.create_tag ('title',
                                indent = 2,
                                weight=Pango.Weight.BOLD,
                                foreground='blue',
                                font='Mono 12')
        self.buffer.create_tag ('subtitle',
                                indent = 2,
                                foreground='blue',
                                font='Mono 8')
        self.buffer.create_tag ('output',
                                foreground = 'blue',
                                font='Mono 10')
        self.buffer.create_tag ('error',
                                foreground='red',
                                style=Pango.Style.OBLIQUE,
                                font='Mono 10')
        self.buffer.create_tag ('prompt',
                                foreground='blue',
                                weight=Pango.Weight.BOLD,
                                font='Mono 10')
        self.buffer.create_tag('0')
        self.buffer.create_tag('readonly', editable=False)
        self.color_pat = re.compile(r'\x01?\x1b\[(.*?)m\x02?')
        for code in ansi_colors:
            self.buffer.create_tag(code,
                                   foreground=ansi_colors[code],
                                   weight=700)
        for text, style in banner or []:
            self.write (text, style)
        iter = self.buffer.get_iter_at_mark(self.buffer.get_insert())
        self.buffer.create_mark ('linestart', iter, True)
        self.view.add_events(Gdk.EventMask.KEY_PRESS_MASK)
        self.view.connect ('key-press-event', self.key_press_event)
        self.add(self.view)
        self.show_all()
        self.connect('destroy', self._on_destroy)
        self.killbuffer = None

        # Console stuff
        self.argv = [] if argv is None else argv
        self.history_init(filename, size)
        self.shell = shell.Shell(user_global_ns, user_local_ns)
        self.stdout = ConsoleOut(self, 'output')
        self.stderr = ConsoleOut(self, 'error')
        self.stdin = ConsoleIn(self)
        self.prompt('prompt')

    def history_init(self, filename, size):
        self.history_file = filename
        self.history_size = size
        self.history = []
        if filename and size > 0:
            try:
                with open(filename, encoding='utf-8', errors='replace') as history:
                    self.history = history.read().splitlines()[-size:]
            except OSError:
                pass
        self.history_reset()

    def history_save(self):
        if self.history_file:
            try:
                with open(self.history_file, 'w', encoding='utf-8') as history:
                    history.writelines(line + '\n' for line in self.history)
            except OSError:
                pass

    def history_add(self, item):
        if item and self.history_size > 0:
            self.history.append(item)
            self.history = self.history[-self.history_size:]
        self.history_reset()

    def history_reset(self):
        self.history_index = len(self.history)
        self.history_draft = ''

    def history_next(self):
        if self.history_index < len(self.history):
            self.history_index += 1
        if self.history_index == len(self.history):
            return self.history_draft
        return self.history[self.history_index]

    def history_prev(self):
        if self.history_index == len(self.history):
            self.history_draft = self.last_line()
        if self.history_index > 0:
            self.history_index -= 1
        if self.history:
            return self.history[self.history_index]
        return self.history_draft

    def grab_focus (self):
        """ Give focus to the TextView """

        self.view.grab_focus()

    def write (self, text, style=None):
        """ Write text using given style (if any) """
        current_style = style
        position = 0

        def insert(segment, tag):
            if not segment:
                return
            end = self.buffer.get_end_iter()
            if tag is None:
                self.buffer.insert(end, segment)
            else:
                self.buffer.insert_with_tags_by_name(end, segment, tag)

        for match in self.color_pat.finditer(text):
            insert(text[position:match.start()], current_style)
            tag = match.group(1)
            current_style = tag if tag in ansi_colors else style
            position = match.end()
        insert(text[position:], current_style)
        self.view.scroll_mark_onscreen(self.buffer.get_insert())

    def overwrite (self, text, style=None):
        """ Overwrite text after prompt with text """

        mark = self.buffer.get_mark('linestart')
        start = self.buffer.get_iter_at_mark(mark)
        end = self.buffer.get_end_iter()
        self.buffer.delete (start,end)
        self.write(text, style)
        self.buffer.place_cursor(self.buffer.get_end_iter())

    def last_line (self):
        """ Get last line (without prompt) """
        
        mark = self.buffer.get_mark('linestart')
        start = self.buffer.get_iter_at_mark(mark)
        end = self.buffer.get_end_iter()
        return self.buffer.get_text (start,end,True)


    def prompt (self, style=None):
        """ Display prompt """

        self.write(self.shell.prompt, style)
        end = self.buffer.get_end_iter()
        self.buffer.place_cursor(end)
        self.buffer.move_mark(self.buffer.get_mark('linestart'), end)
        self.buffer.apply_tag_by_name('readonly', self.buffer.get_start_iter(), end)
        self.history_reset()
        self.view.scroll_mark_onscreen(self.buffer.get_insert())

    def key_press_event (self, widget, event):
        """ Handle key press event """

        keyname = Gdk.keyval_name (event.keyval)

        # A nested GTK loop may deliver input() keystrokes while executing.
        if self.executing and not self.input_mode:
            return True

        # New command
        if keyname in ['Return', 'KP_Enter']:
            line = self.last_line()
            if self.input_mode:
                self.input = line
                self.input_mode = False
                self.write('\n')
            else:
                self.history_add(line)
                self.execute()
            return True

        # Prevent cursor to go back past prompt
        elif keyname in ['Left', 'BackSpace']:
            mark = self.buffer.get_mark('linestart')
            linestart = self.buffer.get_iter_at_mark(mark)
            iter = self.buffer.get_iter_at_mark(self.buffer.get_insert())
            if iter.compare(linestart) <= 0:
                return True

        elif keyname == 'Right':
            return False
        
        # Next history item
        elif keyname == 'Down':
            if not self.input_mode:
                self.overwrite(self.history_next())
            return True

        # Previous history item
        elif keyname == 'Up':
            if not self.input_mode:
                self.overwrite(self.history_prev())
            return True

        # Move cursor just after prompt
        elif keyname == 'Home':
            mark = self.buffer.get_mark('linestart')
            linestart = self.buffer.get_iter_at_mark(mark)
            self.buffer.place_cursor (linestart)
            return True

        # Completion if line not empty
        elif keyname == 'Tab':
            line = self.last_line()
            if self.input_mode:
                return False
            if not line.strip():
                self.overwrite(line + '    ')
                return True
            completed, possibilities = self.shell.complete(line)
            if len(possibilities) > 1:
                self.write('\n')
                for symbol in possibilities:
                    self.write(symbol+'\n')
                self.prompt('prompt')
            self.overwrite(completed)
            return True

        # Controls
        elif event.get_state() & Gdk.ModifierType.CONTROL_MASK:
            if keyname in ['c', 'C'] and not self.buffer.get_has_selection():
                if self.input_mode:
                    self.input_interrupted = True
                    self.input_mode = False
                    self.write('\n')
                else:
                    self.shell.reset()
                    self.write('\nKeyboardInterrupt\n')
                    self.prompt('prompt')
                return True
            elif keyname in ['a','A']:
                mark = self.buffer.get_mark('linestart')
                linestart = self.buffer.get_iter_at_mark(mark)
                self.buffer.place_cursor (linestart)
                return True
            elif keyname in ['e','E']:
                end = self.buffer.get_end_iter()
                self.buffer.place_cursor (end)
                return True
            elif keyname in ['k','K']:
                start = self.buffer.get_iter_at_mark(self.buffer.get_insert())
                linestart = self.buffer.get_iter_at_mark(self.buffer.get_mark('linestart'))
                if start.compare(linestart) < 0:
                    start = linestart
                end = self.buffer.get_end_iter()
                self.killbuffer = self.buffer.get_text(start,end)
                self.buffer.delete(start,end)
                return True
            elif keyname in ['y','Y']:
                if self.killbuffer:
                    iter = self.buffer.get_iter_at_mark(self.buffer.get_insert())
                    linestart = self.buffer.get_iter_at_mark(self.buffer.get_mark('linestart'))
                    if iter.compare(linestart) < 0:
                        iter = self.buffer.get_end_iter()
                    self.buffer.insert(iter, self.killbuffer)
                return True
            elif keyname in ['l', 'L']:
                if not self.input_mode:
                    line = self.last_line()
                    self.buffer.set_text('')
                    self.prompt('prompt')
                    self.overwrite(line)
                return True
            elif keyname in ['d', 'D']:
                if not self.last_line():
                    self.quit()
                    return True

        # Editing before prompt is forbidden
        else:
            mark = self.buffer.get_mark('linestart')
            linestart = self.buffer.get_iter_at_mark(mark)
            iter = self.buffer.get_iter_at_mark(self.buffer.get_insert())
            if iter.compare(linestart) < 0:
                iter = self.buffer.get_end_iter()
                self.buffer.place_cursor (iter)
        return False


    def execute(self):
        if self.executing or self.do_quit:
            return
        # Redirect only Python streams during this command. Redirecting
        # process-wide file descriptors would also affect GnuCash itself.
        original_streams = sys.stdout, sys.stderr, sys.stdin
        self.executing = True
        try:
            sys.stdout, sys.stderr, sys.stdin = self.stdout, self.stderr, self.stdin
            self.shell.eval(self)
        finally:
            sys.stdout, sys.stderr, sys.stdin = original_streams
            self.executing = False
            if self.do_quit:
                self._close_window()
            else:
                self.view.scroll_mark_onscreen(self.buffer.get_insert())

    def _on_destroy(self, widget):
        self.destroyed = True
        self.input_mode = False
        if not self.do_quit:
            self.do_quit = True
            self.history_save()

    def _close_window(self):
        if self.destroyed:
            return
        window = self.get_toplevel()
        if isinstance(window, Gtk.Window):
            window.destroy()
        else:
            self.destroy()

    def quit(self):
        """Close the console, not the application or its GTK main loop."""
        if not self.do_quit:
            self.do_quit = True
            self.input_mode = False
            self.history_save()
            if not self.executing:
                self._close_window()
        return True
