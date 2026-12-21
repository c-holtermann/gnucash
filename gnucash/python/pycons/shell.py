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

import __future__
import ast
import builtins
import code
import os
import re
import rlcompleter
import sys


class BlockConsole(code.InteractiveConsole):
    """Keep normal REPL input, and accept a pasted block of Python code."""

    def resetbuffer(self):
        super().resetbuffer()
        self.block_mode = False

    def push(self, line):
        if '\n' in line or '\r' in line:
            self.block_mode = True
        return super().push(line)

    def runsource(self, source, filename='<input>', symbol='single'):
        if not self.block_mode:
            return super().runsource(source, filename, symbol)

        try:
            # The standard compiler checks completeness and remembers
            # __future__ imports, just as for individual REPL commands.
            compiled = self.compile(source, filename, 'exec')
            if compiled is None:
                return True

            # Parse a suite, but compile its statements in interactive
            # mode so expressions still use the REPL displayhook.
            future_flags = 0
            for name in __future__.all_feature_names:
                future_flags |= getattr(__future__, name).compiler_flag
            flags = compiled.co_flags & future_flags
            tree = compile(source, filename, 'exec',
                           flags | ast.PyCF_ONLY_AST, dont_inherit=True)
            compiled = compile(ast.Interactive(body=tree.body), filename,
                               'single', flags, dont_inherit=True)
        except (OverflowError, SyntaxError, ValueError):
            self.showsyntaxerror(filename)
            return False

        self.runcode(compiled)
        return False


class Shell:
    """Interactive Python interpreter with a shared REPL namespace."""

    def __init__(self, ns_globals=None, ns_locals=None):
        # A REPL needs one namespace so that functions defined by the user
        # can see variables and imports defined in previous commands.
        if ns_globals is None:
            ns_globals = ns_locals if ns_locals is not None else {}
        elif ns_locals is not None and ns_locals is not ns_globals:
            ns_globals.update(ns_locals)
        self.globals = self.locals = ns_globals
        self.interpreter = BlockConsole(ns_globals)
        self.completer = rlcompleter.Completer(ns_globals)
        self.prompt = self.primary_prompt

    @property
    def primary_prompt(self):
        return getattr(sys, 'ps1', '>>> ')

    @property
    def continuation_prompt(self):
        return getattr(sys, 'ps2', '... ')

    def namespace(self):
        return self.globals

    def complete(self, line):
        match = re.search(r'[\w.]+$', line)
        if not match:
            return line, []
        token = match.group()
        possibilities = []
        index = 0
        while True:
            candidate = self.completer.complete(token, index)
            if candidate is None:
                break
            possibilities.append(candidate)
            index += 1
        if possibilities:
            return line[:match.start()] + os.path.commonprefix(possibilities), possibilities
        return line, []

    def reset(self):
        self.interpreter.resetbuffer()
        self.prompt = self.primary_prompt

    def eval(self, console):
        line = console.last_line()
        console.write('\n')
        # Python's default displayhook writes to builtins._, which may be
        # GnuCash's gettext function. Preserve it in the host interpreter.
        original_hook = sys.displayhook
        original_exception_hook = sys.excepthook

        def displayhook(value):
            marker = object()
            saved = getattr(builtins, '_', marker)
            try:
                original_hook(value)
            finally:
                if saved is marker:
                    vars(builtins).pop('_', None)
                else:
                    builtins._ = saved

        try:
            sys.displayhook = displayhook
            # Report interpreter errors in the console with the standard
            # REPL formatting, not the host application's exception hook.
            sys.excepthook = sys.__excepthook__
            more = self.interpreter.push(line)
        except SystemExit:
            # Exiting the embedded console must not exit GnuCash.
            self.reset()
            console.quit()
            return
        finally:
            sys.displayhook = original_hook
            sys.excepthook = original_exception_hook
        self.prompt = self.continuation_prompt if more else self.primary_prompt
        if not console.do_quit:
            console.prompt('prompt')
