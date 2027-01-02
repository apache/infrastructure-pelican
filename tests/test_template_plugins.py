# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

"""Unit coverage for the age_days_lt and regex_replace template plugins."""
import importlib.util
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]


def load_plugin(name):
    """Load the real plugin package with only Pelican's signal API replaced."""
    package = ROOT / "plugins" / name
    module_name = "_template_plugin_test_" + name
    spec = importlib.util.spec_from_file_location(
        module_name, package / "__init__.py",
        submodule_search_locations=[str(package)],
    )
    module = importlib.util.module_from_spec(spec)
    pelican = ModuleType("pelican")
    pelican.signals = SimpleNamespace(generator_init=Mock())
    with patch.dict(sys.modules, {"pelican": pelican, module_name: module}):
        spec.loader.exec_module(module)
    return module, pelican.signals.generator_init


class AgeDaysTests(unittest.TestCase):
    def setUp(self):
        self.plugin, self.signal = load_plugin("age_days_lt")
        self.now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)

    def evaluate(self, dt, days):
        with patch.object(self.plugin.agedayslt, "datetime", wraps=datetime) as clock:
            clock.now.side_effect = lambda tz: (
                self.now.replace(tzinfo=None) if tz is None else self.now.astimezone(tz)
            )
            result = self.plugin.agedayslt.age_days_lt(dt, days)
            clock.now.assert_called_once_with(dt.tzinfo)
            return result

    def test_boundary_is_exclusive(self):
        self.assertTrue(self.evaluate(self.now - timedelta(days=30) + timedelta(seconds=1), 30))
        self.assertFalse(self.evaluate(self.now - timedelta(days=30), 30))
        self.assertFalse(self.evaluate(self.now - timedelta(days=30, seconds=1), 30))

    def test_naive_datetime(self):
        dt = self.now.replace(tzinfo=None) - timedelta(days=3)
        self.assertTrue(self.evaluate(dt, 4))
        self.assertFalse(self.evaluate(dt, 3))

    def test_non_utc_timezone(self):
        dt = (self.now - timedelta(days=2)).astimezone(timezone(timedelta(hours=5, minutes=30)))
        self.assertTrue(self.evaluate(dt, 3))
        self.assertFalse(self.evaluate(dt, 2))

    def test_register_connects_the_generator_hook(self):
        self.plugin.register()
        self.signal.connect.assert_called_once_with(self.plugin.add_test)

    def test_add_test_preserves_existing_template_tests(self):
        existing = object()
        env = SimpleNamespace(tests={"existing": existing})
        self.plugin.add_test(SimpleNamespace(env=env))
        self.assertIs(env.tests["existing"], existing)
        self.assertIs(env.tests["age_days_lt"], self.plugin.agedayslt.age_days_lt)


class RegexReplaceTests(unittest.TestCase):
    def setUp(self):
        self.plugin, self.signal = load_plugin("regex_replace")

    def test_replaces_all_matching_runs(self):
        self.assertEqual(self.plugin.regex_replace("a12 b34", r"\d+", "#"), "a# b#")

    def test_capture_group_replacement(self):
        self.assertEqual(self.plugin.regex_replace("doe, jane", r"(\w+), (\w+)", r"\2 \1"), "jane doe")

    def test_compiled_pattern_and_unicode(self):
        self.assertEqual(self.plugin.regex_replace("café déjà", re.compile(r"\w+"), "X"), "X X")

    def test_no_match_and_empty_string(self):
        self.assertEqual(self.plugin.regex_replace("plain", r"\d+", "#"), "plain")
        self.assertEqual(self.plugin.regex_replace("", r"\d+", "#"), "")

    def test_invalid_regex_is_not_silently_ignored(self):
        with self.assertRaises(re.error):
            self.plugin.regex_replace("abc", "[", "#")

    def test_register_connects_the_generator_hook(self):
        self.plugin.register()
        self.signal.connect.assert_called_once_with(self.plugin.add_filter)

    def test_add_filter_preserves_existing_template_filters(self):
        existing = object()
        env = SimpleNamespace(filters={"existing": existing})
        self.plugin.add_filter(SimpleNamespace(env=env))
        self.assertIs(env.filters["existing"], existing)
        self.assertIs(env.filters["regex_replace"], self.plugin.regex_replace)


if __name__ == "__main__":
    unittest.main()
