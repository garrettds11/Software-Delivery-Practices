# Code Traceability Matrix (CTM) template

Traces code **backward**: why each part exists and what tests it. It is a register of all code, so code that no requirement asks for, added by mistake or on purpose, is visible. It also shows what a change can affect. Use it with the [requirements traceability matrix](requirements_traceability.md).

See the [traceability map](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/traceability-map.svg) ([spec for agents](../diagrams/traceability-map.yaml)) for how this works with the RTM.

**Related:** delivery sequence phases 5, Build, and 6, Integrate ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [RTM](requirements_traceability.md) · [testing](testing.md) · [code security](code-security.md)

## How to use it

- One row for each code file in version control. Do not list every function.
- Point each row to its `REQ-NNN` IDs in the RTM. Shared code lists every requirement it serves. **If there is none, leave the cell blank.** Do not invent one.
- A blank cell is a finding: trace it to a requirement, add the requirement through the normal approval, or remove the code.
- Update the row in the same change as the code.
- Leave merge and release status out. It goes stale in a file; issues and pull requests already record it.
- Where possible, put the ID in test names, commit messages or pull requests, so that a search can check the table.

## Matrix

| Code (path or component) | What it does | Requirements | Tests | Last change | Notes |
|---|---|---|---|---|---|
| `{{path}}` | {{one line}} | {{REQ-NNN, …}} | {{test files or IDs}} | {{commit or PR}} | {{}} |

## Check before a release

- [ ] The check below passes, or every finding has an owner
- [ ] Every path in the table still exists
- [ ] Code and requirements here agree with the RTM

## Check script

Save as `scripts/ctm-check.sh` and run it in continuous integration (CI): `bash scripts/ctm-check.sh docs/ctm.md docs/rtm.yaml src`. The three arguments are your CTM, your RTM and your code folder. It fails on a file with no row, a blank requirement cell or an ID that is not in the RTM.

```bash
#!/usr/bin/env bash
set -euo pipefail
ctm=$1 rtm=$2 dir=$3 status=0
files=$(git ls-files -- "$dir")
[ -f "$ctm" ] && [ -f "$rtm" ] && [ -n "$files" ] || { echo "check the three arguments"; exit 2; }
while IFS= read -r file; do
  row=$(grep -F "| \`$file\` |" "$ctm" || true)
  if [ -z "$row" ]; then echo "NOT REGISTERED: $file"; status=1; continue; fi
  ids=$(cut -d'|' -f4 <<<"$row" | grep -oE 'REQ-[0-9]+' || true)
  if [ -z "$ids" ]; then echo "NO REQUIREMENT: $file"; status=1; continue; fi
  for id in $ids; do
    grep -qE "^\| *$id *\||^ *- id: *\"?$id\"? *$" "$rtm" || { echo "UNKNOWN $id: $file"; status=1; }
  done
done <<<"$files"
exit $status
```

**Limit:** this works on files. It will not see a snippet added inside a file that already has a row. To cover that, review every change against the work item and requirement it names.
