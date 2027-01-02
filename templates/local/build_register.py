#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Builds a YAML requirements register from a PRD, and an HTML page to read it.
# For local repositories, other git hosts and offline work.
# Save as scripts/build_register.py in YOUR project and run it from the project root:
#     python3 scripts/build_register.py
# Needs Python 3 and PyYAML. Runs offline and works with any git host, or none.
# It reads requirement tables and "SHALL" statements from your PRD. Run it again
# to add new requirements: existing entries and IDs are never rewritten.
# Source: https://github.com/garrettds11/Software-Delivery-Practices
import argparse, html, json, pathlib, re, subprocess, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

args = argparse.ArgumentParser(description="Build a requirements register and an HTML view from a PRD.")
args.add_argument("sources", nargs="*", help="PRD file(s). Default: Markdown files with 'prd' in the name.")
args.add_argument("--register", default="docs/requirements.yaml", help="register file (default: %(default)s)")
args.add_argument("--no-view", action="store_true", help="do not write the HTML page")
args.add_argument("--summary", help="also write the summary to this file")
args = args.parse_args()
register = pathlib.Path(args.register)


def find_prds():
    try:
        files = subprocess.check_output(["git", "ls-files", "*.md"], text=True, stderr=subprocess.DEVNULL).splitlines()
    except (OSError, subprocess.CalledProcessError):
        files = []
    if not files:  # not a git repository, or nothing committed yet
        files = [p.as_posix() for p in pathlib.Path(".").rglob("*.md")
                 if not any(part.startswith(".") or part == "node_modules" for part in p.parts)]
    return sorted(f for f in files if "prd" in pathlib.Path(f).name.lower())


sources = [pathlib.Path(s).as_posix() for s in args.sources] or find_prds()
for src in sources:
    if not pathlib.Path(src).is_file():
        sys.exit(f"No such file: {src}")

def clean(s):
    return re.sub(r"\*\*|__|`", "", s).strip()

def key(s):
    return " ".join(clean(s).lower().rstrip(".").split())

found = []  # [id or None, requirement, acceptance, source]
for src in sources:
    fenced, last, where = False, None, src
    for line in pathlib.Path(src).read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or "{{" in line:
            continue
        heading = re.match(r"#+\s*\**\s*(\d+(?:\.\d+)*)", line)
        if heading:
            where = f"{src} section {heading.group(1)}"
        if line.lstrip().startswith("|"):
            cells = [clean(c) for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if len(cells) > 1 and re.fullmatch(r"REQ-\d+", cells[0]) and cells[1]:
                found.append([cells[0], cells[1], cells[2] if len(cells) > 2 else "", where])
            last = None
            continue
        text = clean(re.sub(r"^\s*(?:[-*+]|\d+\.|#+|>)\s+", "", line))
        crit = re.match(r"(?i)acceptance(?: criteri(?:on|a))?\s*:\s*(.+)", text)
        if crit and last is not None:
            found[last][2] = crit.group(1)
            continue
        m = re.match(r"(?:\[?(REQ-\d+)\]?\s*[:.\-]?\s*)?(.*\bSHALL\s+\w.*)", text)
        if m:
            found.append([m.group(1), m.group(2), "", where])
            last = len(found) - 1
        elif text:
            last = None

exists = register.exists()
old_text = register.read_text(encoding="utf-8") if exists else ""
entries = ((yaml.safe_load(old_text) or {}).get("requirements") or []) if exists else []
by_id = {e["id"]: e for e in entries}
for e in entries:  # the first version called this field "statement"
    if "requirement" not in e and "statement" in e:
        e["requirement"] = e["statement"]
by_text = {key(e.get("requirement", "")): e for e in entries}
numbers = [int(i[4:]) for i in list(by_id) + [f[0] for f in found if f[0]] if re.fullmatch(r"REQ-\d+", i)]
next_number = max(numbers, default=0)

new, notes = [], []
for rid, statement, acceptance, where in found:
    src = where.split(" section ")[0]
    if rid and rid in by_id:
        if key(by_id[rid].get("requirement", "")) != key(statement):
            notes.append(f"{rid}: the requirement in {src} differs from the register. Not changed.")
        continue
    if key(statement) in by_text:
        continue
    if not rid:
        next_number += 1
        rid = f"REQ-{next_number:03d}"
        notes.append(f"{rid}: new ID. Add it to {src}.")
    entry = {"id": rid, "requirement": statement, "acceptance": acceptance, "source": where,
             "design": "", "work_item": "", "code": "", "tests": "", "status": "Proposed"}
    by_id[rid] = by_text[key(statement)] = entry
    new.append(entry)

missing = [e["id"] for e in list(entries) + new if not e.get("acceptance")]
if missing:
    notes.append("No acceptance criterion: " + ", ".join(missing))
untested = [e["id"] for e in entries if e.get("status") == "Verified" and not e.get("tests")]
if untested:
    notes.append("Verified but no tests named: " + ", ".join(untested))
if not sources:
    notes.append("No PRD file was found.")

if new or not exists:
    indent = re.search(r"^( *)- ", old_text, re.M)
    pad = indent.group(1) if indent else "  "
    block = "".join(
        pad + "- " + f"\n{pad}  ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in e.items()) + "\n"
        for e in new)
    if exists:
        text = re.sub(r"^requirements:\s*\[\]\s*$", "requirements:", old_text, flags=re.M).rstrip("\n") + "\n" + block
    else:
        text = ("# Requirements register: the official list of requirements, with the RTM columns.\n"
                "# Fill design, work_item, code and tests as the work happens.\n"
                "# Change it by pull request. Never reuse or renumber an ID.\n"
                "# status: Proposed, Approved, In progress, Implemented, Verified, Dropped\n"
                "version: 1\nrequirements:\n" + block)
    check = yaml.safe_load(text).get("requirements") or []
    if len(check) != len(entries) + len(new):
        sys.exit(f"Could not add to {register}: keep 'requirements:' as its last key.")
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(text, encoding="utf-8")



def write_view(rows, path):
    """A read-only page for people. The YAML stays the official list."""
    def cell(entry, name):
        return html.escape(str(entry.get(name) or ""))

    counts = {}
    for entry in rows:
        status = str(entry.get("status") or "No status")
        counts[status] = counts.get(status, 0) + 1
    totals = ", ".join(f"{n} {html.escape(s)}" for s, n in counts.items())
    table = "".join(
        "<tr>" + "".join(f"<td>{cell(e, k)}</td>" for k in ("id", "requirement", "acceptance", "source", "design", "work_item", "code", "tests", "status")) + "</tr>\n"
        for e in rows)
    path.write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Requirements register</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; margin: 2rem; color: #222; }}
h1 {{ margin-bottom: 0; }}
p {{ color: #555; }}
.wrap {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; min-width: 40rem; }}
th, td {{ border: 1px solid #ddd; padding: .5rem .7rem; text-align: left; vertical-align: top; }}
th {{ background: #f5f3ff; }}
td:first-child {{ white-space: nowrap; font-weight: 600; }}
</style>
</head>
<body>
<h1>Requirements register</h1>
<p>{len(rows)} requirement(s){": " + totals if totals else ""}.
Generated from {html.escape(register.name)}; edit that file, not this page.</p>
<div class="wrap">
<table>
<thead><tr><th>ID</th><th>Requirement</th><th>Acceptance criterion</th><th>Source</th><th>Design</th><th>Work item</th><th>Code</th><th>Tests</th><th>Status</th></tr></thead>
<tbody>
{table}</tbody>
</table>
</div>
</body>
</html>
""", encoding="utf-8")


view = register.with_suffix(".html")
if not args.no_view:
    write_view(list(entries) + new, view)

summary = [f"{len(new)} requirement(s) added to {register.as_posix()}."] + [f"- {n}" for n in notes]
if args.summary:
    pathlib.Path(args.summary).write_text("\n".join(summary) + "\n", encoding="utf-8")
print("\n".join(summary))
if not args.no_view:
    print(f"View: {view.as_posix()}")
