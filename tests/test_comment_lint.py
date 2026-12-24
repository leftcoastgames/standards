"""test_comment_lint.py — the universal comment auditor's contract.
Subprocess cases per skin: header, per-def, and body rules, plus discovery.
Vendored exemptions, the flags, and generator parity ride in the later classes.
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import build_project_map
import projectmap_py
from tests.helpers import git_repo, run_tool

LINT = Path(__file__).resolve().parents[1] / "tools" / "comment_lint.py"

PY_OK = '''"""tool.py — a conforming module.
It audits one thing and exits nonzero on any violation.
It reads the tracked files and the rule table below.
"""

def documented() -> None:
    """Documented function."""
    return None
'''
PY_FOUR = '''"""tool.py — a four-line module docstring.
Line two.
Line three.
Line four.
"""
'''
PY_WRAPPED = '''"""tool.py — the wrapped header shape.

Produces: one finding per rule breach, with exit 1 naming each.
Consumes: the rule tables and the tracked files around them.
"""
'''
PY_MISSING = "x = 1\n"
PY_DUNDER = '''"""tool.py — a conforming module.
It audits one thing and exits nonzero on any violation.
It reads the tracked files and the rule table below.
"""

class Thing:
    """The thing."""

    def __init__(self) -> None:
        self.x = 1
'''
PY_NESTED = PY_OK.replace(
    'def documented() -> None:\n    """Documented function."""\n',
    'def documented() -> None:\n    """Documented function."""\n\n    def inner():\n        return 1\n')

GD_OK = '''## tool.gd — a conforming scene script.
## Produces: the movement vector each physics tick.
## Consumes: the Input singleton and the speed constant.
extends Node

## move — advance the node by the scaled step.
func move(delta: float) -> void:
\t# advance by the scaled step
\tposition += direction * speed * delta
'''
GD_HEADER_FOUR = GD_OK.replace(
    "## Consumes: the Input singleton and the speed constant.\n",
    "## Consumes: the Input singleton.\n## And the speed constant too.\n")
GD_NO_DOC = GD_OK.replace("## move — advance the node by the scaled step.\n", "")
GD_BODY_RUN = GD_OK.replace(
    "\t# advance by the scaled step\n", "\t# step one\n\t# step two\n")


def lint(repo: Path, *args: str):
    """Run comment_lint against the fixture repo."""
    return run_tool(LINT, "--root", str(repo), *args, cwd=repo)


class PythonSkin(unittest.TestCase):
    """The strict 3-line module header and the per-def one-liners."""

    def test_conforming_passes(self) -> None:
        """A 3-line header and documented defs exit clean."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_OK})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_four_line_header_fails(self) -> None:
        """A 4-line module docstring is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_FOUR})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("not exactly 3", proc.stdout)

    def test_missing_docstring_fails(self) -> None:
        """A headerless module is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_MISSING})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("module docstring missing", proc.stdout)

    def test_wrapped_produces_header_fails(self) -> None:
        """The blank-line wrapped shape is a finding (#90's D1 ruling)."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_WRAPPED})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("not exactly 3", proc.stdout)

    def test_undocumented_def_fails(self) -> None:
        """A def without a one-liner is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_OK.replace(
                '    """Documented function."""\n', "")})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("has no one-liner", proc.stdout)

    def test_dunders_exempt(self) -> None:
        """__init__ needs no one-liner."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_DUNDER})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_nested_def_flagged(self) -> None:
        """Nested defs are audited too (the projectmap_py superset)."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_NESTED})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("inner", proc.stdout)

class GdScriptSkin(unittest.TestCase):
    """The GDScript header, per-func, and body-comment rules."""

    def test_conforming_passes(self) -> None:
        """3 `##` header lines, one per func, single-line body comments."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"scenes/tool.gd": GD_OK})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_four_line_header_fails(self) -> None:
        """A 4-line `##` header is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"scenes/tool.gd": GD_HEADER_FOUR})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("expected exactly 3", proc.stdout)

    def test_func_without_doc_fails(self) -> None:
        """A func without a `##` one-liner above it is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"scenes/tool.gd": GD_NO_DOC})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("has no `##` one-liner", proc.stdout)

    def test_body_comment_run_fails(self) -> None:
        """A 2-line comment run inside a body is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"scenes/tool.gd": GD_BODY_RUN})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("one line max", proc.stdout)


class RustSkin(unittest.TestCase):
    """The //! header and the /// one-liners on every pub item."""

    def test_conforming_passes(self) -> None:
        """A 3-line //! header and documented pub items exit clean."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.rs": RS_OK})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_missing_header_fails(self) -> None:
        """A module without the //! header is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.rs": RS_NO_HEADER})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("`//!` lines", proc.stdout)

    def test_pub_without_doc_fails(self) -> None:
        """A pub item without /// is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.rs": RS_PUB_NO_DOC})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("no /// one-liner", proc.stdout)

    def test_inline_run_fails(self) -> None:
        """A 2-line // run after the first code line is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.rs": RS_RUN})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("one line max", proc.stdout)

    def test_license_run_exempt(self) -> None:
        """A trailing license block passes (multi-line by legal nature)."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.rs": RS_LICENSE})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

RS_OK = '''//! tool.rs — a conforming module.
//! Produces the sorted index for the query path.
//! Consumes the raw rows and the limit constant.
#![allow(dead_code)]

/// The row record.
pub struct Row {
    pub id: u32,
}

fn helper() -> u32 {
    // keep the limit local
    7
}
'''
RS_NO_HEADER = RS_OK.replace("//! tool.rs — a conforming module.\n", "")
RS_PUB_NO_DOC = RS_OK.replace("/// The row record.\n", "")
RS_RUN = RS_OK.replace(
    "fn helper() -> u32 {\n    // keep the limit local\n",
    "fn helper() -> u32 {\n    // one\n    // two\n")
RS_LICENSE = RS_OK + "// Copyright 2026 someone\n// Licensed under the house\n// rules that follow.\n"

TS_OK = '''/**
 * tool.ts — a conforming module.
 * Audits the queued jobs and renders the summary.
 * Consumes the queue file and the budget constant.
 */

/** Run every queued job. */
export function run(jobs: string[]): void {
  // pick the next job
}

/** The job bucket. */
export class Bucket {
  job: string
  constructor(job: string) {
    this.job = job
  }
  /** Flush the bucket to disk. */
  flush(): void {}
}
'''
TS_BAD_HEADER = TS_OK.replace(" * Audits the queued jobs and renders the summary.\n", "")
TS_FUNC_NO_DOC = TS_OK.replace("/** Run every queued job. */\n", "")


class TsSkin(unittest.TestCase):
    """The /** */ header and the one-liners above functions, classes, methods."""

    def test_conforming_passes(self) -> None:
        """Header, function, class, and method docs pass; constructor exempt."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.ts": TS_OK})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_short_header_fails(self) -> None:
        """A 2-content-line header is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.ts": TS_BAD_HEADER})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("not exactly 3", proc.stdout)

    def test_function_without_doc_fails(self) -> None:
        """An exported function without a one-liner is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"src/tool.ts": TS_FUNC_NO_DOC})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("function run has no one-liner", proc.stdout)

SH_OK = '''#!/usr/bin/env bash
# run.sh — a conforming helper.
#
#   run.sh <input>
set -euo pipefail

# main — drive the pass.
main() {
\t# do the one thing
\techo done
}
# A column-zero block is section commentary and stays legal:
# it explains the file, not a function body.
echo ok
'''
SH_FUNC_NO_DOC = SH_OK.replace("# main — drive the pass.\n", "")
SH_RUN = SH_OK.replace("\t# do the one thing\n", "\t# step one\n\t# step two\n")
SH_NO_HEADER = "#!/usr/bin/env bash\nset -euo pipefail\necho hi\n"
SH_BROKEN = "#!/usr/bin/env bash\n# broken.sh — the parse case.\nif then\nfi\n"


class ShellSkin(unittest.TestCase):
    """The shell header, per-function, indented-run, and bash -n rules."""

    def test_conforming_passes(self) -> None:
        """Header, one-liner docs, single-line bodies, column-0 blocks pass."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/run.sh": SH_OK})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_function_without_doc_fails(self) -> None:
        """A function without a `#` one-liner above it is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/run.sh": SH_FUNC_NO_DOC})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("has no `#` one-liner", proc.stdout)

    def test_indented_run_fails(self) -> None:
        """A 2-line indented comment run is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/run.sh": SH_RUN})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("one line max", proc.stdout)

    def test_missing_header_fails(self) -> None:
        """A script without a header comment in four lines is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/run.sh": SH_NO_HEADER})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("header comment", proc.stdout)

    def test_broken_bash_fails(self) -> None:
        """A script that fails bash -n is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/run.sh": SH_BROKEN})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("bash -n failed", proc.stdout)

class Discovery(unittest.TestCase):
    """What counts as a script, and what stays exempt."""

    def test_extensionless_hook_in_scope(self) -> None:
        """A shebang hook without an extension is audited."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"hooks/pre-commit": "#!/bin/sh\nrun_hook() {\n\techo hi\n}\n"})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("hooks/pre-commit", proc.stdout)

    def test_vendored_code_exempt(self) -> None:
        """addons/ directories and *.min.js bundles stay exempt."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"game/addons/x/plugin.gd": "extends Node\n",
                             "public/phaser.min.js": "function nope() {}\n"})
            proc = lint(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_skip_flag(self) -> None:
        """--skip drops a directory prefix from the audit."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"vendored/tool.py": PY_MISSING})
            self.assertEqual(lint(repo).returncode, 1)
            proc = lint(repo, "--skip", "vendored")
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_summary_flag(self) -> None:
        """--summary prints the per-language inventory."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": PY_OK})
            proc = lint(repo, "--summary")
            self.assertIn("python=1", proc.stdout)


class GeneratorParity(unittest.TestCase):
    """comment_lint agrees with the canonical generators on shared fixtures."""

    def test_python_parity_with_projectmap_py(self) -> None:
        """The same Python fixtures flag under both courts."""
        for name, text in (("ok", PY_OK), ("four", PY_FOUR),
                           ("missing", PY_MISSING), ("wrapped", PY_WRAPPED)):
            with self.subTest(case=name):
                with tempfile.TemporaryDirectory() as tmp:
                    repo = git_repo(Path(tmp) / "repo", {"tools/tool.py": text})
                    flagged = lint(repo).returncode != 0
                    _, entry = projectmap_py.parse_module(repo / "tools" / "tool.py")
                    self.assertEqual(flagged, entry is None)

    def test_gd_parity_with_build_project_map(self) -> None:
        """The same GDScript fixtures flag under both courts."""
        for name, text in (("ok", GD_OK), ("header", GD_HEADER_FOUR),
                           ("nodoc", GD_NO_DOC), ("run", GD_BODY_RUN)):
            with self.subTest(case=name):
                with tempfile.TemporaryDirectory() as tmp:
                    repo = git_repo(Path(tmp) / "repo", {"scenes/tool.gd": text})
                    flagged = lint(repo).returncode != 0
                    issues: list = []
                    lines = build_project_map.blank_multiline_strings(text.splitlines())
                    build_project_map.extract_top_docstring(lines, issues)
                    build_project_map.extract_functions(lines, issues)
                    self.assertEqual(flagged, bool(issues))


if __name__ == "__main__":
    unittest.main()