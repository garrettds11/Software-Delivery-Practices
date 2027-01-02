### PROMPT:
```
I'm working in <your repository> and need to set it up for spec-driven development, using https://github.com/garrettds11/Software-Delivery-Practices as the reference.
```

# Using this repository

This is reference material for your work on **another project**. Read it, adapt it and apply it there. You must not edit, commit to or add files to this repository.

## Setting up a project

Asked to set a repository up, on GitHub:

1. Show the plan, including what the person must do by hand, and wait for approval.
2. Save `templates/github/setup-project.yml` and `build-register.yml`, unchanged, in `.github/workflows/` on the default branch.
3. Run setup with `gh workflow run setup-project.yml`. **If you cannot run it, ask the person to select Run workflow in the Actions tab, and wait. Do not do its work by hand**, neither the files nor the issue.
4. Add the agents file, CI and branches as `templates/branch-and-ci-policy.md` describes. Say what CI checks while there is no code; no check may pass while testing nothing. On GitHub, name the CI jobs `quick-checks` (pull requests into `dev`) and `full-suite` (into `main`); the branch rules require those names. The agents file must state these rules:
   - Every work item and pull request names its requirement IDs.
   - A change in behavior updates the RTM in the same change; a new requirement gets a record there.
   - Work with no requirement is raised with the owner before it is built.
   - A requirement edited or deleted in `docs/req.md` has its RTM record updated in the same pull request.
   - A change that makes the agents file wrong fixes it in the same pull request.
5. Leave `docs/prd.md` and `docs/req.md` blank. Setup needs no application intake and no product description.
6. Add no other files beyond what the workflows and the branch and CI policy call for.
7. Close the setup issue once each of its items is done or the person has deferred it, with any deferral noted on the issue.

Under *Settings* → *Actions* → *General*, which the person controls:

- **Before setup runs:** *Actions permissions* must allow actions created by GitHub. The workflows use `actions/checkout`, and a repository limited to its owner's actions ends each run in `startup_failure`.
- **Before the first RTM build:** "*Allow GitHub Actions to create and approve pull requests*" must be on.

The person also sets the branch rules, by importing [best_practices_main.json](templates/github/best_practices_main.json) and [best_practices_dev.json](templates/github/best_practices_dev.json) once `dev` exists and CI is in place.

Anywhere else, use the local tools below. Never overwrite a file. Do not guess: ask.

## What to use, and when

| When you are asked to | Read | Produce, in the target project |
|---|---|---|
| Take a new request from idea to release | `diagrams/software-delivery-sequence.puml` | The phases and roles, scaled to the project |
| Scope a new app or pick its stack | `templates/intake.md` | Answers, choices with reasons, and open questions. Do not guess an answer. `intake-tool.html` is for people |
| Write or update requirements | `templates/Standard_PRD_Template.md` and `templates/Requirements_Template.md`; `templates/spec-driven.md` shows how the documents fit | `docs/prd.md`, and `docs/req.md` with an acceptance criterion for each requirement |
| Trace requirements to code and tests | `templates/requirements_traceability.md`, `templates/ctm.md` and `diagrams/traceability-map.yaml` | `docs/rtm.yaml` and a CTM, updated in the same change as the code |
| Plan or organize a backlog | `templates/work-tracking.md` | Typed work items and groups in the project's tracker. Ask before creating them |
| Set up branches, tests, CI, reviews or bots | `templates/branch-and-ci-policy.md` and `diagrams/1-branch-model.yaml` to `5-urgent-fix.yaml` | An agents file, CI setup and bot cycles, as its section 11 describes |
| Design how data moves | `templates/data-flow.md`; examples in `diagrams/data-flow-*.yaml` | Element and flow tables, and a drawing if wanted |
| Design or change an HTTP API | `templates/api.md` and `templates/openapi-starter.yaml` | An OpenAPI description, written or changed before the code |
| Model threats | `templates/threat-model.md`; examples in `diagrams/threat-model-*.yaml`, and `threat-model-password-reset.py` for pytm | A threat table on the data flow. Never accept a risk yourself |
| Write or change tests | `templates/testing.md` | Tests in the project's own framework. Never weaken, skip or delete a test to make it pass |
| Write or review code, or set up CI | `templates/code-security.md` and `diagrams/security-finding-lifecycle.yaml` | Security checks and merge blockers. Never accept a risk or dismiss a finding yourself |
| Choose CI services or tools | `templates/ci-and-tool-examples.md` | A choice that fits the project's existing stack. Check current license, price and support first |

When work on the product itself starts, follow the delivery sequence: the PRD, then `req.md`. Build the RTM from `req.md` and keep both matrices current during development.

Each template's **Related** line names its phase in the delivery sequence and the templates that go with it. Follow it when the task reaches further than one row above.

## Tools to add to the target project

Ask before adding any of these, and never overwrite an existing file.

**On GitHub** (these need nothing from the local tools):

- `templates/github/setup-project.yml`: save as `.github/workflows/setup-project.yml`. Run it once. It commits `docs/prd.md` and `docs/req.md` from the templates where they are missing, and opens a setup issue. Disable or delete it afterward.
- `templates/github/build-register.yml`: save as `.github/workflows/build-register.yml`. It runs when `docs/req.md` changes on `main` or `dev`, and by hand. It proposes `docs/rtm.yaml` and `docs/rtm_register.html` as a pull request, into `dev` where `dev` holds the real requirements.

Once `docs/req.md` holds real requirements and is committed, run `gh workflow run build-register.yml`, or ask the person to.

**Local, GitLab or offline:**

- `templates/local/build_register.py`: save as `scripts/build_register.py`. It reads `docs/req.md` and writes the RTM, `docs/rtm.yaml`, with a page to read it.
- `templates/local/issues.py`: save as `scripts/issues.py`, only where there is no issue tracker. It writes, checks and shows `docs/issues.yaml`.
- `templates/local/hooks/`: save into `.githooks/` and run `git config core.hooksPath .githooks`. Never skip a hook.

`templates/local/registers.md` lists the commands. Where `docs/issues.yaml` exists, follow the steps at the top of that file. A new requirement goes in `req.md` or in through `add`; change an existing record with `set`. Only the person approves a requirement.

## How to apply it

- The target project's own rules and the person's instructions come first. Where they differ from this material, follow them and say so.
- These are starting points. Copy only what applies; leave out empty sections and unused options.
- Fill every `{{DOUBLE_BRACES}}` placeholder from the project or by asking. Do not guess.
- In the branch and CI policy, keep each default unless an alternate fits better, and record why.
- A `docs/prd.md` or `docs/req.md` that is still the unfilled template may be filled in. Ask rather than guess.
- The PRD template describes what exists ("As-Is"). For a new product, write those sections as the intended v1 and label them as planned.
- `diagrams/app-planning-process.puml` is only an example of ticket-based intake. The delivery sequence takes precedence.
- Copy only `Standard_PRD_Template.md` (as `docs/prd.md`) and `Requirements_Template.md` (as `docs/req.md`), then fill them in. Do not copy the other Markdown templates; draft the project's documents from them, and those drafts are its source of truth. The files in `templates/github/` and `templates/local/`, and `openapi-starter.yaml`, are meant to be copied.

## Reading order and formats

Use the Markdown, PlantUML and YAML files; you do not need the images. Each drawing in `diagrams/` that has no `.puml` source has a `.yaml` file of the same name listing its nodes and edges, or its threats. Where one differs from a template, the template wins. `templates/exports/`, SVG and PNG files are for people.
