"""Parity tests: fixtures prove the pack reads what the language means, not what text looks like.

The end-to-end comparison against native backends (go list, ast) lives in the consuming
repo; here we pin the contract itself so a grammar bump cannot silently change it.
"""
from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kbf_treesitter import extract  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def _expected(lang):
    return json.load(open(os.path.join(HERE, "fixtures", lang, "expected.json")))


class TestPacks(unittest.TestCase):
    def test_go(self):
        r = extract(os.path.join(HERE, "fixtures", "go", "imports.go"))
        self.assertIsNone(r["error"])
        self.assertEqual(r["imports"], _expected("go"))

    def test_python(self):
        r = extract(os.path.join(HERE, "fixtures", "python", "imports.py"))
        self.assertIsNone(r["error"])
        got = sorted((x[0], x[1]) for x in r["imports"])
        want = sorted((x[0], x[1]) for x in _expected("python"))
        self.assertEqual(got, want)

    def test_template_literals_are_not_imports(self):
        """The whole reason for this backend: text inside strings/prompts is not an edge."""
        import tempfile
        src = 'const s = `import x from "left-pad";`;\nexport const y = 1;\n'
        with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False) as f:
            f.write(src)
        r = extract(f.name)
        self.assertEqual(r["imports"], [])
        os.unlink(f.name)

    def test_unsupported_language_reports_error(self):
        r = extract(__file__.replace(".py", ".rs"))
        self.assertEqual(r["imports"], [])
        self.assertTrue(r["error"])


if __name__ == "__main__":
    unittest.main()
