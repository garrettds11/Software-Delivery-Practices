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

def block(source, name):
    end = f"# --- end {name} ---\n"
    return source[source.index(f"# --- {name}"):source.index(end) + len(end)]


# The workflow only builds the RTM: no page and no add or set commands.
code = script[script.index("import argparse"):]
append = script[script.index("def append_record("):script.index("def set_field(")]
code = code.replace(block(script, "shared"), append).replace(block(script, "commands"), "")
if "--check" in sys.argv and block(script, "shared") != block((root / "templates/local/issues.py").read_text(encoding="utf-8"), "shared"):
    sys.exit("The shared block differs between build_register.py and issues.py")
built = head + "<<'PY'\n" + textwrap.indent(code, " " * 10) + tail
if "--check" in sys.argv:
    sys.exit(0 if built == text else "build-register.yml is out of date: run scripts/build_register_workflow.py")
workflow.write_text(built, encoding="utf-8")
