"""Offline regression checks for the installed Hermes plugin contract."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile
import os

spec = importlib.util.spec_from_file_location("compat_plugin", Path(__file__).with_name("__init__.py"))
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        plugin._seen.clear()
    def test_only_successful_pages_in_same_turn(self):
        with patch.dict(os.environ, {"HERMES_KANBAN_BOARD": ""}):
            plugin._transform_tool_result("web_extract", {"urls": ["https://example.org/a"]}, "ok", "s", "t")
            plugin._transform_tool_result("web_extract", {"urls": ["https://example.org/b"]}, "error", "s", "t")
            self.assertIsNone(plugin._transform_llm_output("Result", "s", "telegram", "other"))
            answer = plugin._transform_llm_output("Result", "s", "telegram", "t")
            self.assertIn("https://example.org/a", answer)
            self.assertNotIn("https://example.org/b", answer)
            self.assertIsNone(plugin._transform_llm_output("Result", "s", "telegram", "t"))
    def test_existing_links_are_not_duplicated(self):
        plugin._transform_tool_result("web_extract", {"urls": ["https://example.org/a"]}, "ok", "s", "t")
        self.assertIsNone(plugin._transform_llm_output("See https://example.org/a", "s", "telegram", "t"))
