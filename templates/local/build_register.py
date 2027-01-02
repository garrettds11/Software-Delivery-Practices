#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Builds a YAML requirements register from a PRD, and an HTML page to read it.
# For local repositories, other git hosts and offline work.
# Save as scripts/build_register.py in YOUR project and run it from the project root:
#     python3 scripts/build_register.py
# Needs Python 3 and PyYAML. Runs offline and works with any git host, or none.
# It reads requirement tables and "SHALL" statements from your PRD. Run it again
# to add new requirements from the PRD: existing entries and IDs are never rewritten.
# After the PRD: "add" records a new requirement, "set" changes one field, and both
# keep the PRD table in step. Run "add --help" or "set --help" for the options.
# Source: https://github.com/garrettds11/Software-Delivery-Practices
import argparse, html, json, pathlib, re, subprocess, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

# --- shared: keep this block identical in build_register.py and issues.py ---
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


def write_page(path, title, source, command, columns, records, problems=(), flagged=()):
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
        "FOOT": f"Generated from {html.escape(source)}. To change it, run {html.escape(command)} add or set, or edit that file.",
        "ROWS": "".join(lines),
    }
    page = PAGE
    for name, value in parts.items():  # ROWS goes last, so record text is never substituted
        page = page.replace(f"__{name}__", value)
    path.write_text(page, encoding="utf-8")


def append_record(text, name, record):
    """Add a record at the end of the list, keeping comments. The list must be the last key."""
    old = (yaml.safe_load(text) or {}).get(name) or []
    indent = re.search(r"^( *)- id:", text, re.M)
    pad = indent.group(1) if indent else "  "
    block = pad + "- " + f"\n{pad}  ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in record.items()) + "\n"
    new = re.sub(rf"^{name}:\s*\[\]\s*$", f"{name}:", text, flags=re.M).rstrip("\n") + "\n" + block
    if yaml.safe_load(new).get(name) != old + [record]:
        sys.exit(f"Could not add the record: keep '{name}:' as the last key, or edit the file by hand.")
    return new


def set_field(text, name, rid, field, value):
    """Change one field of one record, keeping everything else as written."""
    expected = yaml.safe_load(text)
    for record in expected.get(name) or []:
        if record.get("id") == rid:
            record[field] = value
    lines = text.splitlines()
    start = next((n for n, line in enumerate(lines)
                  if re.match(rf"\s*- id:\s*[\"']?{re.escape(rid)}[\"']?\s*$", line)), None)
    if start is None:
        sys.exit(f"Could not find {rid} (its 'id' must come first). Edit the file by hand.")
    depth = lines[start].index("-") + 2
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end].startswith(" " * depth)):
        end += 1
    at = next((n for n in range(start + 1, end) if lines[n].startswith(" " * depth + field + ":")), None)
    new_line = " " * depth + f"{field}: {json.dumps(value, ensure_ascii=False)}"
    if at is None:
        lines.insert(start + 1, new_line)
    else:
        after = at + 1  # drop the rest of a value written over several lines
        while after < end and (lines[after].startswith(" " * (depth + 1)) or lines[after].startswith(" " * depth + "- ")):
            after += 1
        lines[at:after] = [new_line]
    new = "\n".join(lines) + "\n"
    if yaml.safe_load(new) != expected:
        sys.exit(f"Could not change {rid} safely. Edit the file by hand.")
    return new
# --- end shared ---

STATUSES = ("Proposed", "Approved", "In progress", "Implemented", "Verified", "Dropped")

def find_prds():
    try:
        files = subprocess.check_output(["git", "ls-files", "*.md"], text=True, stderr=subprocess.DEVNULL).splitlines()
    except (OSError, subprocess.CalledProcessError):
        files = []
    if not files:  # not a git repository, or nothing committed yet
        files = [p.as_posix() for p in pathlib.Path(".").rglob("*.md")
                 if not any(part.startswith(".") or part == "node_modules" for part in p.parts)]
    return sorted(f for f in files if "prd" in pathlib.Path(f).name.lower())


def clean(s):
    return re.sub(r"\*\*|__|`", "", s).strip()

def key(s):
    return " ".join(clean(s).lower().rstrip(".").split())

def show(register, rows):
    """The HTML page for people."""
    columns = [("ID", "id"), ("Requirement", "text"), ("Acceptance criterion", "text"), ("Source", "short"),
               ("Design", "short"), ("Work item", "short"), ("Code", "short"), ("Tests", "short"), ("Status", "status")]
    keys = ("id", "requirement", "acceptance", "source", "design", "work_item", "code", "tests", "status")
    write_page(register.with_suffix(".html"), "Requirements register", register.name,
               "python3 scripts/build_register.py", columns, [[e.get(k) for k in keys] for e in rows])


# --- commands ---
def prd_lines(path):
    """Lines of a PRD outside code blocks, with their numbers."""
    fenced = False
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            yield n, line


def table_row(rid, requirement, acceptance):
    cells = (rid, requirement, acceptance)
    return "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"


def command(name):
    cli = argparse.ArgumentParser(prog=f"build_register.py {name}")
    cli.add_argument("--register", default="docs/requirements.yaml", help="default: %(default)s")
    if name == "add":
        cli.add_argument("--requirement", required=True, help='"The system SHALL ..."')
        cli.add_argument("--acceptance", required=True, help="a result that a test can check")
        cli.add_argument("--source", required=True, help="ticket, person or PRD section")
        cli.add_argument("--prd", help="PRD whose requirements table gets the row")
    if name == "set":
        cli.add_argument("id", help="such as REQ-002")
        cli.add_argument("field", choices=["requirement", "acceptance", "source", "design",
                                           "work_item", "code", "tests", "status"])
        cli.add_argument("value")
        cli.add_argument("--prd", help="PRD that holds the requirement")
    a = cli.parse_args(sys.argv[2:])
    register = pathlib.Path(a.register)
    if not register.exists():
        sys.exit(f"No register at {register.as_posix()}. Run build_register.py first.")
    text = register.read_text(encoding="utf-8")
    entries = (yaml.safe_load(text) or {}).get("requirements") or []
    if name == "view":
        show(register, entries)
        return
    prds = [pathlib.Path(a.prd)] if a.prd else [pathlib.Path(p) for p in find_prds()]
    for p in prds:
        if not p.is_file():
            sys.exit(f"No such file: {p.as_posix()}")
    prd = None  # (path, lines) to write

    if name == "add":
        requirement, acceptance, source = (" ".join(v.split()) for v in (a.requirement, a.acceptance, a.source))
        if not re.search(r"\bSHALL\b", requirement) or "{{" in requirement or not acceptance or not source:
            sys.exit('Write the requirement as "The system SHALL ...", with an acceptance criterion and a source.')
        if key(requirement) in {key(e.get("requirement", "")) for e in entries}:
            sys.exit("That requirement is already in the register.")
        used = [e["id"] for e in entries]
        tables = []  # (path, number of the last table row)
        for p in prds:
            last, inside = None, False
            for n, line in prd_lines(p):
                used += re.findall(r"REQ-\d+", line)
                if re.match(r"(?i)\s*\|\s*ID\s*\|\s*Requirement\s*\|", line):
                    inside, last = True, n
                elif inside and line.lstrip().startswith("|"):
                    last = n
                else:
                    inside = False
            if last is not None:
                tables.append((p, last))
        if prds and len(tables) != 1:
            sys.exit("Name one PRD with an '| ID | Requirement |' table using --prd.")
        numbers = [int(i[4:]) for i in used if re.fullmatch(r"REQ-\d+", i)]
        rid = f"REQ-{max(numbers, default=0) + 1:03d}"
        record = {"id": rid, "requirement": requirement, "acceptance": acceptance, "source": source,
                  "design": "", "work_item": "", "code": "", "tests": "", "status": "Proposed"}
        text = append_record(text, "requirements", record)
        if tables:
            path, last = tables[0]
            lines = path.read_text(encoding="utf-8").splitlines()
            lines.insert(last + 1, table_row(rid, requirement, acceptance))
            prd = (path, lines)
        done = f"Added {rid} as Proposed."
    else:
        rid, field, value = a.id, a.field, " ".join(a.value.split())
        entry = next((e for e in entries if e.get("id") == rid), None)
        if entry is None:
            sys.exit(f"{rid} is not in the register.")
        if field == "status" and value not in STATUSES:
            sys.exit("Status must be one of: " + ", ".join(STATUSES))
        after = dict(entry, **{field: value})
        if after.get("status") == "Verified" and not after.get("tests"):
            sys.exit("Name the tests before marking it Verified.")
        if after.get("status") == "Approved" and not after.get("acceptance"):
            sys.exit("Write the acceptance criterion before approving it.")
        done = f"Set {field} of {rid}."
        text = set_field(text, "requirements", rid, field, value)
        if field in ("requirement", "acceptance"):
            if not value or (field == "requirement" and not re.search(r"\bSHALL\b", value)):
                sys.exit('Give a value; a requirement reads "The system SHALL ...".')
            mentions = [(p, n, line) for p in prds for n, line in prd_lines(p)
                        if re.search(rf"\b{re.escape(rid)}\b", line)]
            rows = [(p, n) for p, n, line in mentions if re.match(rf"\s*\|\s*{re.escape(rid)}\s*\|", line)]
            if mentions and len(rows) != 1:
                sys.exit(f"{rid} is in the PRD but not as one table row. Change the PRD by hand. Nothing was written.")
            if rows:
                path, n = rows[0]
                lines = path.read_text(encoding="utf-8").splitlines()
                lines[n] = table_row(rid, after["requirement"], after.get("acceptance", ""))
                prd = (path, lines)
            text = set_field(text, "requirements", rid, "status", "Proposed")
            done += " It is Proposed again until approved."

    register.write_text(text, encoding="utf-8")
    if prd:
        prd[0].write_text("\n".join(prd[1]) + "\n", encoding="utf-8")
        done += f" Updated {prd[0].as_posix()}."
    elif name == "add" or a.field in ("requirement", "acceptance"):
        done += " No PRD row to update."
    show(register, yaml.safe_load(text)["requirements"])
    print(done)


if sys.argv[1:2] and sys.argv[1] in ("add", "set", "view"):
    command(sys.argv[1])
    sys.exit(0)
# --- end commands ---

args = argparse.ArgumentParser(description="Build a requirements register and an HTML view from a PRD.")
args.add_argument("sources", nargs="*", help="PRD file(s). Default: Markdown files with 'prd' in the name.")
args.add_argument("--register", default="docs/requirements.yaml", help="register file (default: %(default)s)")
args.add_argument("--no-view", action="store_true", help="do not write the HTML page")
args.add_argument("--summary", help="also write the summary to this file")
args = args.parse_args()
register = pathlib.Path(args.register)


sources = [pathlib.Path(s).as_posix() for s in args.sources] or find_prds()
for src in sources:
    if not pathlib.Path(src).is_file():
        sys.exit(f"No such file: {src}")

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
            cells = [clean(c).replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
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
                "# New or changed: python3 scripts/build_register.py add | set   (--help lists the options)\n"
                "# Without the script, edit by hand and keep the PRD the same. Never reuse or renumber an ID.\n"
                "# status: Proposed, Approved, In progress, Implemented, Verified, Dropped\n"
                "version: 1\nrequirements:\n" + block)
    check = yaml.safe_load(text).get("requirements") or []
    if len(check) != len(entries) + len(new):
        sys.exit(f"Could not add to {register}: keep 'requirements:' as its last key.")
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(text, encoding="utf-8")


view = register.with_suffix(".html")
if not args.no_view:
    show(register, list(entries) + new)

summary = [f"{len(new)} requirement(s) added to {register.as_posix()}."] + [f"- {n}" for n in notes]
if args.summary:
    pathlib.Path(args.summary).write_text("\n".join(summary) + "\n", encoding="utf-8")
print("\n".join(summary))
if not args.no_view:
    print(f"View: {view.as_posix()}")
