"""Tests for the high-level QOF log configuration API."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from gnucash import gnucash_core_c as core, qoflog


class TestQofLog(unittest.TestCase):
    def test_native_domain_level(self):
        # Use a domain specific to this test, leaving actual engine domains alone.
        domain = "gnucash-python-qoflog-test"
        qoflog.set_level(domain, "debug")
        self.assertTrue(core.qof_log_check(domain, core.QOF_LOG_DEBUG))
        self.assertTrue(qoflog.is_enabled(qoflog.DEBUG, domain=domain))

    def test_accepts_native_levels(self):
        with patch.object(core, "qof_log_set_level") as native:
            for level in (qoflog.DEBUG, core.QOF_LOG_DEBUG, "DeBuG"):
                qoflog.set_level("gnc.engine", level)
                native.assert_called_with("gnc.engine", core.QOF_LOG_DEBUG)

    def test_rejects_invalid_level(self):
        with patch.object(core, "qof_log_set_level") as native:
            for level in ("debgu", 0, core.QOF_LOG_FATAL):
                with self.assertRaises(ValueError):
                    qoflog.set_level("gnc.engine", level)
            for level in (True, None, 128.0):
                with self.assertRaises(TypeError):
                    qoflog.set_level("gnc.engine", level)
            native.assert_not_called()

    def test_set_output(self):
        with patch.object(core, "qof_log_init_filename_special") as native:
            qoflog.set_output("stderr")
            native.assert_called_once_with("stderr")
            native.reset_mock()
            qoflog.set_output(Path("gnucash.trace"))
            native.assert_called_once_with("gnucash.trace")

    def test_load_config(self):
        with patch.object(core, "qof_log_parse_log_config") as native:
            qoflog.load_config(Path("log.conf"))
            native.assert_called_once_with("log.conf")

    def test_log_formats_only_if_enabled(self):
        with patch.object(core, "qof_log_check", return_value=False), \
             patch.object(core, "gnc_python_log") as native:
            qoflog.debug("%d", "not an integer")
            native.assert_not_called()
        with patch.object(core, "qof_log_check", return_value=True), \
             patch.object(core, "gnc_python_log") as native:
            qoflog.debug("value=%s", 42)
            native.assert_called_once_with("gnc.python", core.QOF_LOG_DEBUG,
                                           "value=42")

    def test_log_preserves_literal_percent(self):
        with patch.object(core, "qof_log_check", return_value=True), \
             patch.object(core, "gnc_python_log") as native:
            qoflog.info("100% complete; literal %s")
            native.assert_called_once_with("gnc.python", core.QOF_LOG_INFO,
                                           "100% complete; literal %s")

    def test_native_log_output(self):
        # Isolate logger output and domain configuration from the other tests.
        code = """
from gnucash import qoflog
qoflog.set_output('stderr')
qoflog.set_level("", qoflog.WARNING)
domain = 'gnucash-python-qoflog-emission-test'
qoflog.set_level(domain, qoflog.WARNING)
qoflog.debug('disabled-message-4729', domain=domain)
qoflog.set_level(domain, qoflog.DEBUG)
qoflog.debug('enabled-message-4729: 100% complete; literal %s', domain=domain)
qoflog.set_level("gnc.python", qoflog.DEBUG)
qoflog.debug("default-domain-message-4729")
"""
        result = subprocess.run([sys.executable, "-c", code],
                                capture_output=True, text=True, check=True)
        self.assertIn("enabled-message-4729: 100% complete; literal %s",
                      result.stderr)
        self.assertNotIn("disabled-message-4729", result.stderr)
        self.assertIn("default-domain-message-4729", result.stderr)

    def test_default_and_explicit_domain(self):
        with patch.object(core, "qof_log_check", return_value=True) as check, \
             patch.object(core, "gnc_python_log") as native:
            self.assertTrue(qoflog.is_enabled(qoflog.DEBUG))
            check.assert_called_with("gnc.python", core.QOF_LOG_DEBUG)
            qoflog.debug("Default")
            native.assert_called_with("gnc.python", core.QOF_LOG_DEBUG, "Default")
            qoflog.log(qoflog.INFO, "Custom %s", "domain", domain="gnc.python.shell")
            check.assert_called_with("gnc.python.shell", core.QOF_LOG_INFO)
            native.assert_called_with("gnc.python.shell", core.QOF_LOG_INFO,
                                      "Custom domain")
