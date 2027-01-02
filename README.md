# Software Delivery Practices

Templates and process notes for starting and running a software project. They are starting points: copy what applies into the new project and fill it in.

The approach is [spec-driven development](templates/spec-driven.md) (SDD): write down what the software must do, then build and test against it. Together the pages cover the DevOps lifecycle, including continuous integration and continuous delivery (CI/CD). Acronyms are spelled out in the [glossary](GLOSSARY.md).

AI agents: see [AGENTS.md](AGENTS.md) for how to apply this material to your project.

Ideas to improve the flow are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). For other approaches, see [alternatives and related projects](ALTERNATIVES.md).

## Contents

In the order of the [software delivery sequence](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg) ([PlantUML source](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.puml)), which shows who does what from request to operation.

| Phase | Use | To |
|---|---|---|
| 1. Intake | [Application intake](templates/intake.md) ([tool](https://garrettds11.github.io/Software-Delivery-Practices/templates/intake-tool.html)) · [IT service management (ITSM) intake example](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/app-planning-process.svg) ([source](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/app-planning-process.puml)) | Decide what to build and pick a starting stack; see ticket-based intake if you use it |
| 2. Requirements | [Product requirements (PRD)](templates/Standard_PRD_Template.md) ([HTML](https://garrettds11.github.io/Software-Delivery-Practices/templates/exports/Standard_PRD_Template.html), [PDF](https://garrettds11.github.io/Software-Delivery-Practices/templates/exports/Standard_PRD_Template.pdf)) · [Requirements template](templates/Requirements_Template.md) · [Requirements traceability (RTM)](templates/requirements_traceability.md) | Record requirements and trace them forward |
| 3. Design | [Data flow](templates/data-flow.md) · [Threat model](templates/threat-model.md) · [API design](templates/api.md) | Show where data moves, what can go wrong and how systems call each other |
| 4. Plan and set up | [Work tracking](templates/work-tracking.md) · [Branch and CI policy](templates/branch-and-ci-policy.md) · [Code security](templates/code-security.md) · [CI and tool examples](templates/ci-and-tool-examples.md) | Organize the backlog and set the rules and checks |
| 5–6. Build and integrate | [Testing](templates/testing.md) · [Code traceability (CTM)](templates/ctm.md) | Test the code and trace it back to requirements |

## Starting a new project

1. **Orient** with the [software delivery sequence](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg). It shows the roles, human or agent, and every phase. If your organization takes in work through ITSM tickets, see the [ITSM intake example](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/app-planning-process.svg) too.
2. **Record requirements** with the [PRD template](templates/Standard_PRD_Template.md). It is written for an existing build; for a new product, treat the "As-Is" sections as the intended v1. Write the requirements themselves in `req.md`, from the [requirements template](templates/Requirements_Template.md).
3. **Set ground rules** with the [branch and CI policy template](templates/branch-and-ci-policy.md). Draft the project's agents file, CI setup and bot cycles from it, then leave the template out of the project. Add the test rules from the [testing template](templates/testing.md) and the checks from the [code security template](templates/code-security.md).
   Organize the backlog with the [work tracking framework](templates/work-tracking.md).
4. **Trace the work** with the [RTM](templates/requirements_traceability.md) and [CTM](templates/ctm.md). Start the RTM with the requirements and keep both current as code lands.

## Set up another project

Use the part that matches where your project lives. The GitHub workflows need nothing from the local tools.

### On GitHub

A GitHub Actions workflow adds `docs/prd.md` and `docs/req.md`, copied from the templates, and opens an issue with the setup prompt and a checklist. It never overwrites a file and needs no API key.

Tell your agent:

```text
I'm working in <your repository> and need to set it up for spec-driven development, using https://github.com/garrettds11/Software-Delivery-Practices as the reference.
```

It follows [Setting up a project](AGENTS.md#setting-up-a-project). To do it yourself:

1. Save <a href="templates/github/setup-project.yml" download>setup-project.yml</a> and <a href="templates/github/build-register.yml" download>build-register.yml</a> in `.github/workflows/` on your project's default branch.
2. Under **Settings → Actions → General → Actions permissions**, allow actions created by GitHub, or the workflows will not start. Then open **Actions**, choose **Set up requirements-driven development** and select **Run workflow**. Run it once, then disable or delete it.
3. Give the new issue to your agent, or work through it yourself.
4. Before the first build, turn on **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**. **Build the requirements traceability matrix** then runs whenever `docs/req.md` changes on `main` or `dev`, and you can run it yourself. It proposes `docs/rtm.yaml` and `docs/rtm_register.html`, a page for reading it, as a pull request, into `dev` if you have one. It adds new requirements; edits and deletions are reported for you to apply to the RTM.
5. Once CI has jobs named `quick-checks` and `full-suite` and `dev` exists, import the branch rules, <a href="templates/github/best_practices_main.json" download>best_practices_main.json</a> and <a href="templates/github/best_practices_dev.json" download>best_practices_dev.json</a>, under **Settings → Rules → Rulesets → New ruleset → Import a ruleset**.

### Local, GitLab or offline

Clone this repository next to your project and give your agent the sentence at the top of `AGENTS.md`, with the local path in place of the URL. For the RTM and an issues register that work without a host, follow [local registers](templates/local/registers.md).

## Make it yours

Copy what you need into your own project and change it: fork the repository, or save single files. Templates are [CC0](LICENSE-TEMPLATES), so no credit is needed. The [PRD](templates/Standard_PRD_Template.md) and [application intake](templates/intake.md) pages each say how to use and adapt them.

## How it fits together

[![Delivery pipeline](diagrams/delivery-pipeline.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/delivery-pipeline.svg)

Build and Integrate follow `feature` → `dev` → `main`. Each issue gets its own branch, quick checks and a review guard `dev`, and the full test suite guards `main`.

[![Branch model](diagrams/1-branch-model.png)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/1-branch-model.png)

More diagrams: [traceability](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/traceability-map.svg) · [security findings](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/security-finding-lifecycle.svg) · [feature into dev](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/2-feature-into-dev.png) · [dev into main](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/3-dev-into-main.png) · [where tests run](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/4-where-tests-run.png) · [urgent fix](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/5-urgent-fix.png)

People can read the drawings; agents can read the text source beside each one in `diagrams/` (for example, [`delivery-pipeline.yaml`](diagrams/delivery-pipeline.yaml)). Each template starts with a **Related** line that links its delivery phase and companion templates.

## Layout

```
templates/   intake, PRD, requirements, branch/CI policy, data flow, threat model, API design, testing, security, CI examples, RTM, CTM and work tracking
  exports/   HTML and PDF copies of the PRD template
scripts/     builds the intake tool from intake.md
diagrams/    all diagrams, with their PlantUML, YAML or pytm sources
```

## Editing

- `templates/intake-tool.html` is generated. After editing `templates/intake.md`, run `python3 scripts/build_intake_tool.py`; the Pages build fails if you forget.
- `templates/Standard_PRD_Template.md` is the source for the PRD. The HTML and PDF copies do not update by themselves.
- Each drawing in `diagrams/` without a `.puml` source has a `.yaml` spec for machines. Change the drawing and its spec together.
- The pipeline, traceability and security SVG files are edited by hand. They repeat phases, rules and fix times from the delivery sequence and templates, so change them together.
- After editing a `.puml` file in `diagrams/`, render it again: `plantuml -tsvg diagrams/software-delivery-sequence.puml` or `plantuml -tsvg diagrams/app-planning-process.puml`.
- The site is built by `.github/workflows/pages.yml`. Give a new page its title and menu position in `_config.yml`, and keep `render_with_liquid: false` on it so `{{PLACEHOLDERS}}` survive.

## License

Copyright 2027 garrettds11.

- **Templates** in `templates/`, including their exports, fill-in text and the workflow and ruleset files in `templates/github/`: [CC0 1.0](LICENSE-TEMPLATES). Fill them in and reuse them with no credit needed.
- **Other documents and diagrams**, including their YAML and PlantUML sources: [CC BY 4.0](LICENSE). Reuse and adapt them with credit.
- **Code examples**, meaning scripts, program code and configuration samples, including those inside templates, and `.py` files, except the workflow and ruleset files above: [MIT](LICENSE-CODE).
