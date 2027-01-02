# Local registers

Requirements and issues registers for projects on your own computer, on GitLab or anywhere without GitHub Actions. They work offline and need Python 3 and PyYAML (`python3 -m pip install pyyaml`). On Windows, type `python` instead of `python3`.

| File | What it holds | Page to read it |
|---|---|---|
| `docs/rtm.yaml` | The [requirements traceability matrix](../requirements_traceability.md) (RTM) | `docs/rtm_register.html` |
| `docs/issues.yaml` | Work items. Use it only where there is no issue tracker | `docs/issues.html` |

The YAML files are the records. The pages are read-only and are rebuilt by the scripts.

## Set up

| Save this | As |
|---|---|
| <a href="build_register.py" download>build_register.py</a> | `scripts/build_register.py` |
| <a href="issues.py" download>issues.py</a> | `scripts/issues.py` |
| <a href="hooks/pre-commit" download>pre-commit</a> and <a href="hooks/commit-msg" download>commit-msg</a> | `.githooks/` |

1. Commit the copied files.
2. Run `git config core.hooksPath .githooks`. On Linux or macOS, also run `chmod +x .githooks/*`. If the project already has hooks, add these to them instead.
3. Copy the [requirements template](../Requirements_Template.md) to `docs/req.md` and fill it in. The [PRD template](../Standard_PRD_Template.md) guides that conversation.
4. Run `python3 scripts/build_register.py`, then `python3 scripts/issues.py`.

## Daily use

Run these from the project root.

**A new requirement** (from a ticket, a person, a bug or a review). Add a block to `docs/req.md` and run `build_register.py` again, or add it straight to the RTM. Either way it starts as `Proposed`:

```text
python3 scripts/build_register.py add --requirement "The system SHALL export a report as PDF." --acceptance "The file opens in a PDF reader" --source "ticket from the owner"
```

**Change a record** in the RTM, not in `req.md`. Changing the `requirement` or `acceptance` returns it to `Proposed`:

```text
python3 scripts/build_register.py set REQ-002 status Approved
python3 scripts/build_register.py set REQ-002 tests "test_export"
```

Fields: `requirement`, `acceptance`, `source`, `design`, `work_item`, `code`, `tests`, `status`.

**A new issue.** Repeat `--req` or `--done` for more than one:

```text
python3 scripts/issues.py add --title "Export report as PDF" --type feature --req REQ-002 --done "The file opens in a PDF reader"
```

**Change an issue:**

```text
python3 scripts/issues.py set ISS-001 status "In progress"
```

Fields: `title`, `type`, `wanted`, `done_when`, `requirements`, `group`, `status`, `branch`. The RTM's `work_item` column follows the issues.

**Check everything:** `python3 scripts/issues.py --check`. Add `--help` after any `add` or `set` to list its options.

## Rules

- Take one issue at a time, and name its ID in every commit.
- No requirement for the work? Add one, and have the owner approve it before building.
- An issue is `Done` only when its requirements name their tests.
- A refused command writes nothing. Fix the cause; do not work around it.

You can edit the YAML by hand. Then run `python3 scripts/issues.py` to check. Hooks catch mistakes, but anyone with write access can skip them.
