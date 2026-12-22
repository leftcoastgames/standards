"""The law-repo test harness (#31): stdlib unittest, zero dependencies.

Importing this package puts tools/ on sys.path so the test modules can
import the auditors directly.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))