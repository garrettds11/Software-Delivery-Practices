### PROMPT:
```
Read https://github.com/garrettds11/Software-Delivery-Practices, starting with AGENTS.md.
Set up this project from it: draft a PRD, RTM, agents file and CI workflow that fit what is already here.
Never overwrite an existing file, don't guess--ask--and show the plan before writing.
```

# Using this repository

This is reference material for your work on **another project**. Read it, adapt it and apply it there. You must not edit, commit to or add files to this repository.

## What to use, and when

| When you are asked to | Read | Produce, in the target project |
|---|---|---|
| Take a new request from idea to release | `diagrams/software-delivery-sequence.puml` | The phases and roles, scaled to the project |
| Scope a new app or pick its stack | `templates/intake.md` | Answers, choices with reasons, and open questions. Do not guess an answer. `intake-tool.html` is for people |
| Write or update requirements | `templates/prd.md`; `templates/spec-driven.md` shows how the documents fit | A PRD with an acceptance criterion for each requirement |
| Trace requirements to code and tests | `templates/rtm.md`, `templates/ctm.md` and `diagrams/traceability-map.yaml` | An RTM and a CTM, updated in the same change as the code |
| Plan or organize a backlog | `templates/work-tracking.md` | Typed work items and groups in the project's tracker. Ask before creating them |
| Set up branches, tests, CI, reviews or bots | `templates/branch-and-ci-policy.md` and `diagrams/1-branch-model.yaml` to `5-urgent-fix.yaml` | An agents file, CI setup and bot cycles, as its section 11 describes |
| Design how data moves | `templates/data-flow.md`; examples in `diagrams/data-flow-*.yaml` | Element and flow tables, and a drawing if wanted |
| Design or change an HTTP API | `templates/api.md` and `templates/openapi-starter.yaml` | An OpenAPI description, written or changed before the code |
| Model threats | `templates/threat-model.md`; examples in `diagrams/threat-model-*.yaml`, and `threat-model-password-reset.py` for pytm | A threat table on the data flow. Never accept a risk yourself |
| Write or change tests | `templates/testing.md` | Tests in the project's own framework. Never weaken, skip or delete a test to make it pass |
| Write or review code, or set up CI | `templates/code-security.md` and `diagrams/security-finding-lifecycle.yaml` | Security checks and merge blockers. Never accept a risk or dismiss a finding yourself |
| Choose CI services or tools | `templates/ci-and-tool-examples.md` | A choice that fits the project's existing stack. Check current license, price and support first |

For a new project, start with the delivery sequence, then the PRD, then the branch and CI policy. Start the RTM with the PRD and keep both matrices current during development.

Each template's **Related** line names its phase in the delivery sequence and the templates that go with it. Follow it when the task reaches further than one row above.

## Tools to add to the target project

Ask before adding any of these, and never overwrite an existing file.

**On GitHub** (these need nothing from the local tools):

- `templates/github/setup-project.yml`: save as `.github/workflows/setup-project.yml`. It opens a setup issue.
- `templates/github/build-register.yml`: once there is a PRD, save as `.github/workflows/build-register.yml`. It proposes `docs/requirements.yaml` as a pull request. The person must first turn on *Settings* → *Actions* → *General* → "*Allow GitHub Actions to create and approve pull requests*".

Both must be on the default branch to run.

**Local, GitLab or offline:**

- `templates/local/build_register.py`: save as `scripts/build_register.py`. It writes the requirements register and a page to read it.
- `templates/local/issues.py`: save as `scripts/issues.py`, only where there is no issue tracker. It writes, checks and shows `docs/issues.yaml`.
- `templates/local/hooks/`: save into `.githooks/` and run `git config core.hooksPath .githooks`. Never skip a hook.

`templates/local/registers.md` lists the commands. Where `docs/issues.yaml` exists, follow the steps at the top of that file. Record new or changed requirements with `add` and `set`, not by rebuilding. Only the person approves a requirement.

## How to apply it

- The target project's own rules and the person's instructions come first. Where they differ from this material, follow them and say so.
- These are starting points. Copy only what applies; leave out empty sections and unused options.
- Fill every `{{DOUBLE_BRACES}}` placeholder from the project or by asking. Do not guess.
- In the branch and CI policy, keep each default unless an alternate fits better, and record why.
- The PRD template describes what exists ("As-Is"). For a new product, write those sections as the intended v1 and label them as planned.
- `diagrams/app-planning-process.puml` is only an example of ticket-based intake. The delivery sequence takes precedence.
- Do not copy the Markdown templates into the target project. Draft its documents from them; those drafts are its source of truth. The files in `templates/github/` and `templates/local/`, and `openapi-starter.yaml`, are meant to be copied.

## Reading order and formats

Use the Markdown, PlantUML and YAML files; you do not need the images. Each drawing in `diagrams/` that has no `.puml` source has a `.yaml` file of the same name listing its nodes and edges, or its threats. Where one differs from a template, the template wins. `templates/exports/`, SVG and PNG files are for people.
