"""__init__.py — the law-repo test harness (#31): stdlib unittest, no deps.
Importing this package puts tools/ on sys.path for the test modules.
The auditors become importable directly by the test files.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))