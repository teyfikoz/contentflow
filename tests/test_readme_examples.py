"""README drift test: every ```python block in README.md must run, and every
`print(expr)  # value` comment must equal the real output.

Mark blocks that need network, credentials, files or optional extras with an
HTML comment on the line before the fence:   <!-- readme-test: skip -->
Comments that are prose (contain "~", "...", "e.g") are not compared.
"""
import ast
import contextlib
import io
import re
from pathlib import Path

import pytest

README = Path(__file__).resolve().parent.parent / "README.md"
PRINT_RE = re.compile(r"^(?P<indent>\s*)print\((?P<expr>.+)\)\s+#\s*(?P<expected>.+?)\s*$")
BLOCK_RE = re.compile(r"(?P<pre>(?:<!--[^>]*-->\s*)?)```python\n(?P<code>.*?)```", re.S)


def _canon(value: str):
    value = value.strip()
    try:
        return repr(ast.literal_eval(value))
    except Exception:
        return value.strip("'\"")


def _expected(comment: str):
    e = re.sub(r"\s+\(.*\)$", "", comment).strip()
    if any(x in e for x in ("~", "≈", "...", "…", "e.g", "etc")):
        return None
    try:
        return repr(ast.literal_eval(e))
    except Exception:
        return e if re.fullmatch(r"[\w.\-+%/:]+", e) else None


def _blocks():
    text = README.read_text(encoding="utf-8")
    for m in BLOCK_RE.finditer(text):
        if "readme-test: skip" not in m["pre"]:
            yield text[: m.start()].count("\n") + 1, m["code"]


def test_readme_python_blocks_run_and_match():
    ns: dict = {"__name__": "__readme__"}
    failures = []
    for start, code in _blocks():
        lines = code.splitlines()
        checks = []
        for i, line in enumerate(lines):
            m = PRINT_RE.match(line)
            if m and _expected(m["expected"]) is not None:
                key = f"l{start + i + 1}"
                checks.append((key, m["expr"], _expected(m["expected"])))
                lines[i] = f"{m['indent']}__out__[{key!r}] = str({m['expr']})"
        ns["__out__"] = {}
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile("\n".join(lines), f"README.md:{start}", "exec"), ns)
        except Exception as exc:  # noqa: BLE001
            failures.append(f"README.md:{start} block raised {type(exc).__name__}: {exc}")
        for key, expr, exp in checks:
            if key in ns["__out__"] and _canon(ns["__out__"][key]) != _canon(exp):
                failures.append(f"README.md:{key[1:]} {expr} -> {ns['__out__'][key]!r}, documented {exp}")
    if not README.exists():
        pytest.skip("no README")
    assert not failures, "\n".join(failures)
