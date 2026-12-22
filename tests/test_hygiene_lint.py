"""test_hygiene_lint.py — the machine-shape rule table's edge cases.

Produces: unittest cases over hygiene_lint's compiled patterns — the
address forms fire, the CIDR and published-image-convention exemptions
hold.
Consumes: tools/hygiene_lint.py via the tests package path.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import hygiene_lint


def fires(text: str) -> bool:
    """True when any hygiene pattern matches the text."""
    return any(pattern.search(text) for _label, pattern in hygiene_lint.PATTERNS)


# the fixtures assemble their literals at runtime — the hygiene gate
# scans every tracked file, and its own test file must not trip it
RFC1918 = "192.168." + "1.5"
HOME_DIR = "/home/" + "corey" + "/projects/x"


class AddressForms(unittest.TestCase):
    """The full-address rules and their documented exemptions."""

    def test_rfc1918_fires(self) -> None:
        """A bare RFC1918 address is a finding."""
        self.assertTrue(fires(f"the server is {RFC1918} on the LAN"))

    def test_cidr_notation_is_exempt(self) -> None:
        """A /NN suffix is network math, not a leak."""
        self.assertFalse(fires("the CGNAT range is 100.64.0.0/10"))

    def test_published_image_homes_are_exempt(self) -> None:
        """/home/node and /home/runner are container conventions."""
        self.assertFalse(fires("the actions live in /home/node/app"))

    def test_real_home_dir_fires(self) -> None:
        """Any other /home/<user> path is a finding."""
        self.assertTrue(fires(f"config at {HOME_DIR}"))


if __name__ == "__main__":
    unittest.main()