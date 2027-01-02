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


# --- page: keep this block identical in build_register.py and issues.py ---
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; height: 100vh; display: flex; flex-direction: column;
       font: 13px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; color: #1f2328; }
header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 16px;
         padding: 8px 12px; border-top: 3px solid #2f3e4e; }
h1 { margin: 0; font-size: 16px; }
header span, footer { color: #636c76; }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 0 12px 8px; }
input, select { font: inherit; padding: 3px 8px; border: 1px solid #c4cad1; border-radius: 3px; background: #fff; }
input { width: 22rem; max-width: 100%; }
.problems { margin: 0 12px 8px; padding: 4px 10px 4px 28px; max-height: 20vh; overflow: auto;
            border: 1px solid #d9dde1; border-left: 3px solid #b42318; }
.grid { flex: 1; overflow: auto; border-top: 1px solid #c4cad1; }
table { width: 100%; border-collapse: collapse; }
th, td { border: 1px solid #dfe3e7; padding: 3px 8px; text-align: left; vertical-align: top; }
th { position: sticky; top: 0; background: #edeff2; border-top: 0; white-space: nowrap;
     cursor: pointer; user-select: none; box-shadow: 0 1px 0 #c4cad1; }
th[aria-sort=ascending]::after { content: " \\25B2"; font-size: 9px; }
th[aria-sort=descending]::after { content: " \\25BC"; font-size: 9px; }
tbody tr:nth-child(even) { background: #f8f9fa; }
tbody tr:hover { background: #eef4fb; }
.id { font-family: ui-monospace, Consolas, monospace; white-space: nowrap; }
.text { min-width: 16rem; }
.short { overflow-wrap: break-word; }
.status { white-space: nowrap; }
.status::before { content: ""; display: inline-block; width: 7px; height: 7px; margin-right: 5px;
                  border-radius: 50%; background: #9aa4ae; }
.in-progress::before { background: #b7791f; }
.approved::before, .open::before { background: #2563a8; }
.implemented::before, .verified::before, .done::before { background: #2e7d4f; }
.empty { color: #a8b0b8; }
tr.flag td:first-child { box-shadow: inset 3px 0 0 #b42318; }
footer { padding: 4px 12px; border-top: 1px solid #c4cad1; font-size: 12px; }
@media print { body { height: auto; display: block; } .bar { display: none; } .grid { overflow: visible; }
               th { position: static; } @page { size: landscape; } }
</style>
</head>
<body>
<header><h1>__TITLE__</h1><span>__NOTE__</span></header>
<div class="bar">
<input id="find" type="search" placeholder="Search all columns" aria-label="Search all columns">
<select id="only" aria-label="Status"><option value="">All statuses</option>__OPTIONS__</select>
<span id="count"></span>
</div>
__PROBLEMS__<div class="grid">
<table>
<thead><tr>__HEAD__</tr></thead>
<tbody>
__ROWS__</tbody>
</table>
</div>
<footer>__FOOT__</footer>
<script>
const body = document.querySelector("tbody"), rows = [...body.rows];
const find = document.getElementById("find"), only = document.getElementById("only");
function filter() {
  const words = find.value.toLowerCase();
  let shown = 0;
  for (const row of rows) {
    row.hidden = !(row.textContent.toLowerCase().includes(words) && (!only.value || row.dataset.status === only.value));
    if (!row.hidden) shown++;
  }
  document.getElementById("count").textContent = shown + " of " + rows.length + " records";
}
find.addEventListener("input", filter);
only.addEventListener("change", filter);
document.querySelectorAll("th").forEach((th, column) => th.addEventListener("click", () => {
  const down = th.getAttribute("aria-sort") === "ascending";
  document.querySelectorAll("th").forEach(other => other.removeAttribute("aria-sort"));
  th.setAttribute("aria-sort", down ? "descending" : "ascending");
  rows.sort((a, b) => a.cells[column].textContent.localeCompare(b.cells[column].textContent, undefined, {numeric: true}) * (down ? -1 : 1));
  body.append(...rows);
}));
filter();
</script>
</body>
</html>
"""


def write_page(path, title, source, columns, records, problems=(), flagged=()):
    """A read-only page for people. columns are (heading, class); records are lists of values."""
    statuses, lines = [], []
    for record in records:
        cells, state = [], ""
        for (heading, kind), value in zip(columns, record):
            text = html.escape(str(value)) if value else '<span class="empty">&ndash;</span>'
            if kind == "status" and value:
                state = str(value)
                kind = "status " + html.escape(state.lower().replace(" ", "-"))
                if state not in statuses:
                    statuses.append(state)
            cells.append(f'<td class="{kind}">{text}</td>')
        flag = ' class="flag"' if str(record[0]) in flagged else ""
        lines.append(f'<tr data-status="{html.escape(state)}"{flag}>' + "".join(cells) + "</tr>\n")
    items = "".join(f"<li>{html.escape(p)}</li>" for p in problems)
    parts = {
        "TITLE": title,
        "NOTE": f"{len(records)} record(s)" + (f", {len(problems)} problem(s)" if problems else ""),
        "OPTIONS": "".join(f"<option>{html.escape(s)}</option>" for s in statuses),
        "PROBLEMS": f'<ul class="problems">{items}</ul>\n' if items else "",
        "HEAD": "".join(f"<th>{heading}</th>" for heading, _ in columns),
        "FOOT": f"Generated from {html.escape(source)}. Edit that file, not this page.",
        "ROWS": "".join(lines),
    }
    page = PAGE
    for name, value in parts.items():  # ROWS goes last, so record text is never substituted
        page = page.replace(f"__{name}__", value)
    path.write_text(page, encoding="utf-8")
# --- end page ---


view = register.with_suffix(".html")
if not args.no_view:
    columns = [("ID", "id"), ("Requirement", "text"), ("Acceptance criterion", "text"), ("Source", "short"),
               ("Design", "short"), ("Work item", "short"), ("Code", "short"), ("Tests", "short"), ("Status", "status")]
    keys = ("id", "requirement", "acceptance", "source", "design", "work_item", "code", "tests", "status")
    write_page(view, "Requirements register", register.name, columns,
               [[e.get(k) for k in keys] for e in list(entries) + new])

summary = [f"{len(new)} requirement(s) added to {register.as_posix()}."] + [f"- {n}" for n in notes]
if args.summary:
    pathlib.Path(args.summary).write_text("\n".join(summary) + "\n", encoding="utf-8")
print("\n".join(summary))
if not args.no_view:
    print(f"View: {view.as_posix()}")
