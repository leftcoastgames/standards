#!/usr/bin/env python3
"""godot_a11y_audit.py — the Godot scene a11y audit (tscn text parser).

Godot has no off-the-shelf a11y linter, so this is the hand-rolled
form: every interactive Control node in a tracked .tscn scene must
carry an accessibility_name (the Godot 4.5+ property). Instanced
nodes carry no type attribute and are skipped (their roots own the
property). Run from the repo root:

    python3 tools/godot_a11y_audit.py [--project-dir godot]

Interactive set: Button, TextureButton, LinkButton, CheckBox,
CheckButton, OptionButton, ItemList, LineEdit, TextEdit, HSlider,
VSlider, SpinBox, TabContainer, MenuBar.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

INTERACTIVE = {
    "Button", "TextureButton", "LinkButton", "CheckBox", "CheckButton",
    "OptionButton", "ItemList", "LineEdit", "TextEdit", "HSlider",
    "VSlider", "SpinBox", "TabContainer", "MenuBar",
}
NODE = re.compile(r'^\[node name="([^"]+)" type="([^"]+)"')
PROP = re.compile(r"^\s*accessibility(_name|_description|_extra)\s*=")


def scenes(project_dir):
    out = subprocess.run(
        ["git", "ls-files", "--", f"{project_dir}/**/*.tscn", f"{project_dir}/*.tscn"],
        capture_output=True, text=True, check=True)
    return sorted(set(line for line in out.stdout.splitlines() if line))


def audit_scene(path):
    """(node name) for every interactive node missing an accessibility property."""
    missing = []
    current_type = None
    current_name = None
    has_accessibility = False
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        node = NODE.match(line)
        if node:
            if current_type in INTERACTIVE and not has_accessibility:
                missing.append(f"{current_name} ({current_type})")
            current_type, current_name = node.group(2), node.group(1)
            has_accessibility = False
            continue
        if current_type and PROP.match(line):
            has_accessibility = True
    if current_type in INTERACTIVE and not has_accessibility:
        missing.append(f"{current_name} ({current_type})")
    return missing


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-dir", default="godot")
    args = parser.parse_args()

    files = scenes(args.project_dir)
    failures = 0
    for scene in files:
        for entry in audit_scene(scene):
            print(f"godot_a11y: FAIL — {scene}: interactive node without "
                  f"accessibility_name: {entry}", file=sys.stderr)
            failures += 1
    if failures:
        print(f"godot_a11y: {failures} finding(s)", file=sys.stderr)
        return 1
    print(f"godot_a11y: clean ({len(files)} scenes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
