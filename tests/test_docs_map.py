"""test_docs_map.py — the docs-map generator's extraction rules.

Produces: unittest cases for docs_map's first_heading and first_comment
against fixture files (h1 extraction, the shebang exception, the
fallback stem).
Consumes: tools/docs_map.py via the tests package path.
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import docs_map


class FirstHeading(unittest.TestCase):
    """The h1 extraction with the stem fallback."""

    def test_h1_extracted(self) -> None:
        """The first `# ` line becomes the heading."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "doc.md"
            doc.write_text("# The Title\n\nbody\n", encoding="utf-8")
            self.assertEqual(docs_map.first_heading(doc), "The Title")

    def test_stem_fallback(self) -> None:
        """No h1 means the filename stem."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "doc.md"
            doc.write_text("just prose\n", encoding="utf-8")
            self.assertEqual(docs_map.first_heading(doc), "doc")


class FirstComment(unittest.TestCase):
    """The script-header extraction with the shebang exception."""

    def test_comment_after_shebang(self) -> None:
        """The first non-shebang comment line is the header."""
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "tool.sh"
            script.write_text("#!/usr/bin/env bash\n# the helper — purpose\nset -euo pipefail\n",
                              encoding="utf-8")
            self.assertEqual(docs_map.first_comment(script), "the helper — purpose")

    def test_no_comment_falls_back(self) -> None:
        """A script without a header comment reports the fallback."""
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "tool.sh"
            script.write_text("#!/usr/bin/env bash\nset -euo pipefail\n", encoding="utf-8")
            self.assertEqual(docs_map.first_comment(script), "(no header comment)")


if __name__ == "__main__":
    unittest.main()