#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Copy the register script into the GitHub workflow, so both behave the same.

python3 scripts/build_register_workflow.py          rewrite the workflow
python3 scripts/build_register_workflow.py --check  fail if it is out of date
"""
import pathlib, sys, textwrap

root = pathlib.Path(__file__).resolve().parent.parent
script = (root / "templates/local/build_register.py").read_text(encoding="utf-8")
workflow = root / "templates/github/build-register.yml"
text = workflow.read_text(encoding="utf-8")
head, rest = text.split("<<'PY'\n", 1)
tail = rest[rest.index("          PY\n"):]

def page_block(source):
    return source[source.index("# --- page:"):source.index("# --- end page ---")]


# The workflow writes no page, so the page code stays out of it.
code = script[script.index("import argparse"):].replace(page_block(script) + "# --- end page ---\n", "")
if "--check" in sys.argv and page_block(script) != page_block((root / "templates/local/issues.py").read_text(encoding="utf-8")):
    sys.exit("The page block differs between build_register.py and issues.py")
built = head + "<<'PY'\n" + textwrap.indent(code, " " * 10) + tail
if "--check" in sys.argv:
    sys.exit(0 if built == text else "build-register.yml is out of date: run scripts/build_register_workflow.py")
workflow.write_text(built, encoding="utf-8")
