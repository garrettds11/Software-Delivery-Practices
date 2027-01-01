# CI and tool examples

Examples for the [branch and CI policy](branch-and-ci-policy.md) and [code security template](code-security.md). CI is continuous integration: each change is built and tested automatically. CD is continuous delivery or deployment: what passes is ready to release, or is released. The examples are options, not a required stack. Pick one tool for each need, and check its current license, price and support before adopting it.

**Related:** delivery sequence phase 4, Plan and set up ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [branch and CI policy](branch-and-ci-policy.md) · [testing](testing.md) · [code security](code-security.md)

## CI services

| Service | Configuration file | Your own machine is called |
|---|---|---|
| GitHub Actions | `.github/workflows/*.yml` | Self-hosted runner |
| GitLab CI/CD | `.gitlab-ci.yml` | Self-managed runner |
| Azure Pipelines | `azure-pipelines.yml` | Self-hosted agent |
| Bitbucket Pipelines | `bitbucket-pipelines.yml` | Self-hosted runner |
| CircleCI | `.circleci/config.yml` | Self-hosted runner |
| Jenkins | `Jenkinsfile` | Agent |
| AWS CodeBuild | `buildspec.yml` | (runs in AWS) |
| None | Git hooks and scripts | Your computer |

## The same quick check in four places

Each one only calls `scripts/quick.sh`, so the project can move between services. 

**How to use an example**

1. Copy one CI example into the file named in the table above.
2. Replace each `{{NAME}}`, braces included, with a value from the table below. Keep any quotes around it.
3. Change nothing else in the CI file.
4. Add `scripts/quick.sh` as described below. The script shown works for Python only; for another language its commands must be rewritten.
5. Search your copy for `{{`. Nothing should be left.
6. Open a test pull request, and one that should fail. The setup is not proven until both behave as expected.

If you do not know a value, or the example does not fit the project, stop and ask. Do not guess or add fields.

**What has been checked:** the Python script was run on a small sample project. The GitHub, GitLab and Azure examples passed a structure check with sample values. The Jenkins example was not checked. None has been run on a CI service.

| Value | Put in it | Example |
|---|---|---|
| `{{BRANCH}}` | The branch pull requests go into | `dev` |
| `{{MINUTES}}` | Time limit, a number | `10` |
| `{{RUNNER}}` | GitHub runner, Linux | `ubuntu-latest` |
| `{{CHECKOUT_SHA}}` | Full commit of the `actions/checkout` release you chose | 40 characters |
| `{{IMAGE}}` | GitLab container image with your language and bash | `python:3.12` |
| `{{VM_IMAGE}}` | Azure machine image, Linux | `ubuntu-latest` |
| `{{AGENT_LABEL}}` | Label of a Linux Jenkins agent with Python 3 and `venv` | `linux` |

### The script each one calls

**This repository does not provide `scripts/quick.sh`.** Add it to your project. It installs its own tools, so the CI files need no install step. This one is for Python on Linux or macOS, with at least one test and any dependencies listed in `requirements.txt`:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
. .venv/bin/activate
pip install --quiet ruff pytest
if [ -f requirements.txt ]; then pip install --quiet -r requirements.txt; fi
ruff format --check .
ruff check .
python -m pytest -q
```

Make it executable before committing (`git add --chmod=+x scripts/quick.sh`) and add `.venv/` to `.gitignore`. For another language, replace the lines after `cd` with its install, lint and test commands, and choose matching machines or images.

### GitHub Actions

```yaml
on:
  pull_request:
    branches: ["{{BRANCH}}"]
    types: [opened, synchronize, reopened, ready_for_review]
permissions:
  contents: read
jobs:
  quick:
    if: github.event.pull_request.draft == false
    runs-on: "{{RUNNER}}"
    timeout-minutes: {{MINUTES}}
    steps:
      - uses: actions/checkout@{{CHECKOUT_SHA}}
      - run: ./scripts/quick.sh
```

### GitLab CI/CD

```yaml
quick:
  image: "{{IMAGE}}"
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event" && $CI_MERGE_REQUEST_TARGET_BRANCH_NAME == "{{BRANCH}}" && $CI_MERGE_REQUEST_TITLE !~ /^Draft:/
  timeout: {{MINUTES}}m
  script:
    - ./scripts/quick.sh
```

### Azure Pipelines

For code in GitHub or Bitbucket. Azure Repos ignores `pr:` and uses a branch policy to start the build.

```yaml
trigger: none
pr:
  branches:
    include: ["{{BRANCH}}"]
  drafts: "false"
pool:
  vmImage: "{{VM_IMAGE}}"
jobs:
  - job: quick
    timeoutInMinutes: "{{MINUTES}}"
    steps:
      - script: ./scripts/quick.sh
```

### Jenkins (multibranch pipeline)

```groovy
pipeline {
  agent { label '{{AGENT_LABEL}}' }
  options { timeout(time: {{MINUTES}}, unit: 'MINUTES') }
  stages {
    stage('Quick checks') {
      when { changeRequest target: '{{BRANCH}}' }
      steps { sh './scripts/quick.sh' }
    }
  }
}
```

## Quick check tools by language

| Language | Build or compile | Format and lint | Tests |
|---|---|---|---|
| C / C++ | GCC, Clang, MSVC (with CMake) | clang-format, clang-tidy | CTest, GoogleTest |
| Python | (interpreted; type check with mypy or Pyright) | Ruff | pytest |
| JavaScript / TypeScript | `tsc` (TypeScript) | Prettier, ESLint | Vitest, Jest |
| Go | `go build` | `gofmt`, golangci-lint | `go test` |
| Java | `javac` (with Maven or Gradle) | Spotless, Checkstyle | JUnit |
| .NET | `dotnet build` | `dotnet format` | `dotnet test` |
| Rust | `cargo build` | `rustfmt`, Clippy | `cargo test` |
| Shell / PowerShell | (interpreted) | ShellCheck, PSScriptAnalyzer | Bats, Pester |
| Terraform / OpenTofu | `validate` | `fmt`, TFLint | `terraform test`, `tofu test` |
| **Browser (end-to-end), any language** | (use the language's row) | (use the language's row) | Playwright, Cypress |

## Linters for other files

| File | Linter |
|---|---|
| Markdown | markdownlint |
| YAML | yamllint |
| GitHub Actions workflows | actionlint |
| Dockerfile | Hadolint |
| SQL | SQLFluff |
| CSS | Stylelint |
| HTML | HTMLHint |

## Terraform or OpenTofu quick check

Use this as `scripts/quick.sh` for infrastructure code at the root of the repository. The build machine must already have the tool installed; if it does not, the CI example needs an added setup step. For OpenTofu, replace `terraform` with `tofu`.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
```

This script has not been run.

## Security tools

| Need | Examples |
|---|---|
| Secret scanning | GitHub secret scanning, GitLab secret detection, TruffleHog, Betterleaks, Gitleaks (security fixes only) |
| Dependency audit | Dependabot, Renovate (updates), OSV-Scanner, `npm audit`, `pip-audit` |
| Static analysis | CodeQL, Semgrep, Bandit (Python) |
| Containers and infrastructure code | Trivy, Grype (containers), Checkov (infrastructure) |
| Dynamic testing | ZAP |

Security tools run with access to your code, so pin them by commit or image digest like any other dependency.
