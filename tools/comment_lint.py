#!/usr/bin/env python3
"""comment_lint.py — the universal comment-law auditor (AGENTS.md §2).
Every tracked script — any language, any directory — wears its §2 skin.
The per-stack generators are the skin reference; vendored code stays exempt.
"""
import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

MAX_LINE = 100
MODULE_LINES = 3
SCRIPT_EXTS = (".sh", ".bash", ".py", ".gd", ".rs",
               ".ts", ".tsx", ".mts", ".cts", ".mjs", ".cjs", ".js")
VENDORED_PARTS = {"addons", "node_modules", "vendor", "third_party", "third-party"}
VENDORED_SUFFIX = (".min.js",)


def raw_docstring(node: ast.AST):
    """The docstring's exact text, or None when the node has none."""
    body = getattr(node, "body", None)
    if not body:
        return None
    first = body[0]
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
        value = first.value.value
        if isinstance(value, str):
            return value
    return None


def tracked(root: Path) -> list:
    """Every tracked path under the audit root."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                         capture_output=True, check=True)
    return [name for name in out.stdout.decode().split("\0") if name]


def language_for(name: str) -> str:
    """The skin key for one tracked script path."""
    suffix = PurePosixPath(name).suffix
    if suffix in (".sh", ".bash"):
        return "shell"
    if suffix == ".py":
        return "python"
    if suffix == ".gd":
        return "gdscript"
    if suffix == ".rs":
        return "rust"
    return "ts"


def in_scope(root: Path, names: list, skips: list) -> list:
    """(path, language) pairs: script extensions, or a shebang file with none."""
    pairs: list = []
    for name in sorted(set(names)):
        if any(name == skip or name.startswith(skip + "/") for skip in skips):
            continue
        parts = PurePosixPath(name).parts
        if any(part in VENDORED_PARTS for part in parts[:-1]):
            continue
        if name.endswith(VENDORED_SUFFIX):
            continue
        suffix = PurePosixPath(name).suffix
        if suffix in SCRIPT_EXTS:
            pairs.append((name, language_for(name)))
        elif not suffix:
            try:
                with (root / name).open("r", errors="replace") as handle:
                    if handle.readline().startswith("#!"):
                        pairs.append((name, "shell"))
            except OSError:
                continue  # absent from the working tree is `git status`'s concern
    return pairs

def check_summary(rel: str, node, src_lines: list) -> list:
    """One finding per def or class without a one-liner on the opening quotes."""
    if node.name.startswith("__") and node.name.endswith("__"):
        return []  # dunder definitions are exempt by convention
    kind = "class" if isinstance(node, ast.ClassDef) else "function"
    raw = raw_docstring(node)
    if raw is None:
        return [f"{rel}:{node.lineno} — {kind} {node.name} has no one-liner"]
    first = raw.split("\n", 1)[0].strip()
    if not first:
        return [f"{rel}:{node.lineno} — {kind} {node.name} summary must sit on the opening quotes"]
    if not first.endswith("."):
        return [f"{rel}:{node.lineno} — {kind} {node.name} summary must end with a period"]
    if len(src_lines[node.body[0].lineno - 1].rstrip("\n")) > MAX_LINE:
        return [f"{rel}:{node.body[0].lineno} — {kind} {node.name} summary exceeds {MAX_LINE} columns"]
    return []


def check_python(rel: str, tree, src_lines: list) -> list:
    """The Python skin: a 3-line module docstring, one-liners on every def."""
    msgs: list = []
    raw = raw_docstring(tree)
    doc = tree.body[0] if tree.body else None
    if raw is None:
        msgs.append(f"{rel}:1 — module docstring missing")
    elif raw.startswith("\n"):
        msgs.append(f"{rel}:{doc.lineno} — module docstring must start on the opening quotes")
    else:
        doc_lines = raw.rstrip("\n").split("\n")
        if len(doc_lines) != MODULE_LINES:
            where = f"{rel}:{doc.lineno}"
            msgs.append(f"{where} — module docstring has {len(doc_lines)} lines, not exactly {MODULE_LINES}")
        for i, line in enumerate(doc_lines):
            if not line.strip().endswith("."):
                msgs.append(f"{rel}:{doc.lineno + i} — module doc line {i + 1} must end with a period")
            if len(src_lines[doc.lineno + i - 1].rstrip("\n")) > MAX_LINE:
                msgs.append(f"{rel}:{doc.lineno + i} — module doc line {i + 1} exceeds {MAX_LINE} columns")
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            msgs.extend(check_summary(rel, node, src_lines))
    return msgs

def gd_code_only(line: str) -> str:
    """The line with string literals blanked and any trailing comment cut."""
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
    s = re.sub(r"'(?:\\.|[^'\\])*'", "''", s)
    cut = s.find("#")
    return s[:cut] if cut != -1 else s


def gd_comment_text(line: str) -> str:
    """The comment's text with the marker and one following space stripped."""
    s = line.strip().lstrip("#")
    if s.startswith(" "):
        s = s[1:]
    return s.rstrip()


def gd_indent(line: str) -> int:
    """The leading whitespace width of a line."""
    return len(line) - len(line.lstrip())


def blank_multiline_strings(lines: list) -> list:
    """Blank the lines inside triple-quoted strings, so samples cannot parse."""
    out, inside = [], False
    for line in lines:
        if inside:
            if line.count('"""') % 2 == 1:
                inside = False
            out.append("")
        else:
            if line.count('"""') % 2 == 1:
                inside = True
            out.append(line)
    return out


def gd_scan_signature(lines: list, i: int):
    """Consume the possibly multi-line signature at lines[i]; return (parts, next)."""
    parts: list = []
    while i < len(lines):
        stripped = lines[i].strip()
        parts.append(stripped)
        code = gd_code_only(stripped).strip()
        if code.count("(") - code.count(")") <= 0:
            return parts, i + 1
        i += 1
    return parts, i


GD_FUNC = re.compile(r"^(?:static\s+)?func\s+([A-Za-z_]\w*)\s*\(")
GD_CLASS = re.compile(r"^class\s+([A-Za-z_]\w*)\b")

def check_gd(rel: str, lines: list) -> list:
    """The GDScript skin: 3 `##` header lines, one `##` per func, 1-line bodies."""
    msgs: list = []
    run = 0
    while run < len(lines) and lines[run].strip().startswith("#"):
        run += 1
    if run == 0:
        msgs.append(f"{rel}:1 — top docstring missing: exactly 3 `##` lines required")
    elif run != 3:
        msgs.append(f"{rel}:1 — top docstring is {run} comment line(s), expected exactly 3")
    for n in range(min(run, MODULE_LINES)):
        if not lines[n].strip().startswith("##"):
            msgs.append(f"{rel}:{n + 1} — top docstring line {n + 1} must start with `##`")
        elif not gd_comment_text(lines[n]):
            msgs.append(f"{rel}:{n + 1} — top docstring line {n + 1} is empty")
    class_stack: list = []
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        ind = gd_indent(lines[i])
        while class_stack and ind <= class_stack[-1][0]:
            class_stack.pop()
        matched = GD_CLASS.match(stripped)
        if matched and gd_code_only(stripped).rstrip().endswith(":"):
            class_stack.append((ind, matched.group(1)))
            i += 1
            continue
        matched = GD_FUNC.match(stripped)
        if matched:
            lineno = i + 1
            prefix = ".".join(name for _, name in class_stack)
            qual = f"{prefix}.{matched.group(1)}" if prefix else matched.group(1)
            _, i = gd_scan_signature(lines, i)
            b = lineno - 2
            while b >= 0 and lines[b].strip().startswith("@") and gd_indent(lines[b]) == ind:
                b -= 1  # annotations glue to the func; the doc sits above them
            d = b
            while d >= 0 and lines[d].strip().startswith("#"):
                d -= 1
            doc_run = lines[d + 1: b + 1]
            if not doc_run:
                msgs.append(f"{rel}:{lineno} — func {qual} has no `##` one-liner above it")
            elif any(gd_indent(x) != ind for x in doc_run):
                msgs.append(f"{rel}:{lineno} — func {qual} docstring must sit at the func's indent")
            elif len(doc_run) > 1:
                msgs.append(f"{rel}:{lineno} — func {qual} docstring is {len(doc_run)} lines, expected 1")
            elif not doc_run[0].strip().startswith("##"):
                msgs.append(f"{rel}:{lineno} — func {qual} docstring must use `##`, not `#`")
            elif not gd_comment_text(doc_run[0]):
                msgs.append(f"{rel}:{lineno} — func {qual} docstring is empty")
            j = i
            while j < len(lines):
                if lines[j].strip().startswith("#"):
                    k = j
                    while k < len(lines) and lines[k].strip().startswith("#"):
                        k += 1
                    if gd_indent(lines[j]) > ind:
                        if k - j > 1:
                            msgs.append(f"{rel}:{j + 1} — {k - j} comment lines inside {qual} (one line max)")
                        if any(lines[c].strip().startswith("##") for c in range(j, k)):
                            msgs.append(f"{rel}:{j + 1} — `##` inside {qual}: docstrings sit above the func")
                    j = k
                    continue
                if lines[j].strip() and gd_indent(lines[j]) <= ind:
                    break  # the body is over; the next construct begins
                j += 1
            i = j
            continue
        i += 1
    return msgs

PUB_ITEM = re.compile(r"^\s*pub (fn|struct|enum|trait|type|const|static|mod)\s+(\w+)")


def check_rs(rel: str, lines: list) -> list:
    """The Rust skin: a 3-line //! header and /// one-liners on every pub item."""
    msgs: list = []
    head = 0
    while head < 4 and head < len(lines) and re.match(r"\s*#!\[", lines[head]):
        head += 1  # inner attributes may sit before the module header
    def at(offset: int) -> bool:
        """True when the offset line opens with //!."""
        return offset < len(lines) and lines[offset].lstrip().startswith("//!")
    if not (at(head) and at(head + 1) and at(head + 2)) or at(head + 3):
        msgs.append(f"{rel}:{head + 1} — module header must be exactly 3 `//!` lines")
    code_start = len(lines)
    for i, line in enumerate(lines):
        t = line.strip()
        if t == "" or t.startswith("//!") or t.startswith("///") or t.startswith("//"):
            continue
        code_start = i
        break
    for i, line in enumerate(lines):
        matched = PUB_ITEM.match(line)
        if not matched:
            continue
        j = i - 1
        while j >= 0 and re.match(r"\s*#\[", lines[j]):
            j -= 1  # attributes sit between the doc and the item
        prev = lines[j].strip() if j >= 0 else ""
        if not re.match(r"^///\s*\S", prev):
            msgs.append(f"{rel}:{i + 1} — pub {matched.group(1)} {matched.group(2)} has no /// one-liner")
    i = code_start
    while i < len(lines):
        t = lines[i].strip()
        if not (t.startswith("//") and not t.startswith("///") and not t.startswith("//!")):
            i += 1
            continue
        run_len = 0
        j = i
        licensed = False
        while j < len(lines):
            t2 = lines[j].strip()
            if t2.startswith("//") and not t2.startswith("///") and not t2.startswith("//!"):
                if re.search(r"Copyright|Licensed under|netlib|Permission to use|Apache License", t2, re.I):
                    licensed = True  # license notices are multi-line by legal nature
                run_len += 1
                j += 1
            else:
                break
        if run_len >= 2 and not licensed:
            msgs.append(f"{rel}:{i + 1} — inline comment run of {run_len} lines (one line max)")
        i = j
    return msgs

TS_FUNCTION = re.compile(r"^(?:export )?(?:async )?function ([a-zA-Z_$][\w$]*)[<(]")
TS_CLASS = re.compile(r"^export class ([A-Z][\w$]*)")
TS_METHOD = re.compile(r"^ {2}(?:override |private |public |get |set |async |static )*([a-zA-Z_$][\w$]*)\(")
TS_CONTROL = {"if", "for", "while", "switch", "constructor", "return", "catch"}


def ts_header(rel: str, lines: list) -> list:
    """The /** */ module header with exactly three ` * ` content lines."""
    msgs: list = []
    if not lines or lines[0].strip() != "/**":
        msgs.append(f"{rel}:1 — module header must open with `/**` on line 1")
        return msgs
    body = 0
    for line in lines[1:]:
        t = line.strip()
        if t == "*/":
            break
        if not t.startswith("* "):
            msgs.append(f"{rel}:2 — module header lines must read ` * <text>`")
            return msgs
        body += 1
    if body != MODULE_LINES:
        msgs.append(f"{rel}:1 — module header has {body} content lines, not exactly {MODULE_LINES}")
    return msgs


def ts_doc_above(lines: list, index: int):
    """The /** */ one-liner directly above index, or None."""
    if index == 0:
        return None
    matched = re.match(r"^/\*\* (.*) \*/$", lines[index - 1].strip())
    return matched.group(1) if matched else None


def check_ts(rel: str, lines: list) -> list:
    """The TS/JS skin: the header plus one-liners above functions, classes, methods."""
    msgs = ts_header(rel, lines)
    in_type_body = False
    current_class = None
    for i, line in enumerate(lines):
        if in_type_body:
            if line.strip() == "}":
                in_type_body = False
            continue
        if re.match(r"^export (interface|type) ", line) and line.strip().endswith("{"):
            in_type_body = True
            continue
        class_match = TS_CLASS.match(line)
        if class_match:
            if ts_doc_above(lines, i) is None:
                msgs.append(f"{rel}:{i + 1} — class {class_match.group(1)} has no one-liner")
            current_class = class_match.group(1)
            continue
        function_match = TS_FUNCTION.match(line)
        if function_match:
            if ts_doc_above(lines, i) is None:
                msgs.append(f"{rel}:{i + 1} — function {function_match.group(1)} has no one-liner")
            current_class = None
            continue
        method_match = TS_METHOD.match(line)
        if method_match:
            name = method_match.group(1)
            if name in TS_CONTROL:
                continue
            trimmed = line.strip()
            if not (trimmed.endswith("{") or trimmed.endswith("(")):
                continue  # call statements are not definitions
            if "=>" in trimmed:
                continue  # arrow callbacks end with `{` too; definitions never carry one
            if ts_doc_above(lines, i) is None:
                where = f"class {current_class}.{name}" if current_class else f"method {name}"
                msgs.append(f"{rel}:{i + 1} — {where} has no one-liner")
    return msgs

SH_FUNCTION = re.compile(r"^\s*([\w-]+)\s*\(\)\s*\{")


def check_sh(rel: str, path: Path) -> list:
    """The shell skin: header in 4 lines, one `#` per func, 1-line bodies, bash -n."""
    msgs: list = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as error:
        return [f"{rel}:1 — unreadable ({error})"]
    if not any(line.startswith("#") and not line.startswith("#!") for line in lines[:4]):
        msgs.append(f"{rel}:1 — no header comment within the first four lines")
    for i, line in enumerate(lines):
        matched = SH_FUNCTION.match(line)
        if not matched:
            continue
        above = lines[i - 1].strip() if i else ""
        above_two = lines[i - 2].strip() if i > 1 else ""
        if not (above.startswith("#") and not above.startswith("#!")):
            msgs.append(f"{rel}:{i + 1} — func {matched.group(1)} has no `#` one-liner above it")
        elif above_two.startswith("#") and not above_two.startswith("#!"):
            msgs.append(f"{rel}:{i + 1} — func {matched.group(1)} docstring is multi-line (one line max)")
    i = 4
    while i < len(lines):
        line = lines[i]
        if (line.strip().startswith("#") and not line.strip().startswith("#!")
                and line[:1] in (" ", "\t")):
            j = i
            while (j < len(lines) and lines[j].strip().startswith("#")
                   and lines[j][:1] in (" ", "\t")):
                j += 1
            if j - i >= 2:
                msgs.append(f"{rel}:{i + 1} — indented comment run of {j - i} lines (one line max)")
            i = j
            continue
        i += 1
    parse = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
    if parse.returncode != 0:
        msgs.append(f"{rel}:1 — bash -n failed: {parse.stderr.strip()[:120]}")
    return msgs


def lint_file(root: Path, rel: str, language: str) -> list:
    """One skin pass over one tracked script file."""
    path = root / rel
    if language == "shell":
        return check_sh(rel, path)
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        return [f"{rel}:1 — unreadable ({error})"]
    lines = text.splitlines()
    if language == "python":
        try:
            tree = ast.parse(text)
        except SyntaxError as error:
            return [f"{rel}:{error.lineno or 1} — does not parse ({error.msg})"]
        return check_python(rel, tree, lines)
    if language == "gdscript":
        return check_gd(rel, blank_multiline_strings(lines))
    if language == "rust":
        return check_rs(rel, lines)
    return check_ts(rel, lines)


def main() -> int:
    """Audit every in-scope script and exit 1 on any violation."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="the repo root to audit (default: cwd)")
    parser.add_argument("--skip", action="append", default=[],
                        help="exclude a directory prefix (repeatable)")
    parser.add_argument("--summary", action="store_true",
                        help="print the per-language inventory with the verdict")
    args = parser.parse_args()
    root = Path(args.root)
    pairs = in_scope(root, tracked(root), args.skip)
    violations: list = []
    broken: set = set()
    counts: dict = {}
    for rel, language in pairs:
        counts[language] = counts.get(language, 0) + 1
        found = lint_file(root, rel, language)
        if found:
            broken.add(rel)
            violations.extend(found)
    inventory = ", ".join(f"{lang}={n}" for lang, n in sorted(counts.items()))
    if args.summary:
        print(f"comment_lint: {len(pairs)} scripts in scope: {inventory}")
    # the authorship law (2026-12-26): the em dash is the first detected
    # signature of AI-authored text. Advisory while the per-repo
    # authorship issues are open; the flip to strict is a later
    # deliberate commit.
    signed: list = []
    for rel, _language in pairs:
        try:
            if "\u2014" in (root / rel).read_text(encoding="utf-8", errors="replace"):
                signed.append(rel)
        except OSError:
            pass
    if signed:
        print(f"emdashes: advisory ({len(signed)} script(s) carry the signature; "
              "strict after the authorship issues clear)")
    if violations:
        print(f"comment_lint: {len(violations)} violation(s) in {len(broken)} of {len(pairs)} scripts")
        for violation in violations:
            print(f"  {violation}")
        return 1
    print(f"comment_lint: clean ({len(pairs)} scripts: {inventory})")
    return 0


if __name__ == "__main__":
    sys.exit(main())