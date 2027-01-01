# CI and tool examples

Examples for the [branch and CI policy](branch-and-ci-policy.md) and [code security template](code-security.md). They are options, not a required stack. Pick one tool for each need, and check its current license, price and support before adopting it.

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

Each one only calls `scripts/quick.sh`, so the project can move between services. **This repository does not provide that script.** Each project writes its own, with its quick tier from the branch and CI policy. For example, in a Python project:

```bash
#!/usr/bin/env bash
set -euo pipefail
ruff format --check .
ruff check .
pytest -q
```

Make it executable before committing: `git add --chmod=+x scripts/quick.sh`.

### GitHub Actions

```yaml
on:
  pull_request:
    branches: [dev]
    types: [opened, synchronize, reopened, ready_for_review]
permissions:
  contents: read
jobs:
  quick:
    if: ${{ !github.event.pull_request.draft }}
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@FULL_COMMIT_SHA
      - run: ./scripts/quick.sh
```

### GitLab CI/CD

```yaml
quick:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event" && $CI_MERGE_REQUEST_TARGET_BRANCH_NAME == "dev" && $CI_MERGE_REQUEST_TITLE !~ /^Draft:/
  timeout: 10m
  script:
    - ./scripts/quick.sh
```

### Azure Pipelines

For code in GitHub or Bitbucket. Azure Repos ignores `pr:` and uses a branch policy to start the build.

```yaml
trigger: none
pr:
  branches:
    include: [dev]
  drafts: false
pool:
  vmImage: ubuntu-latest
jobs:
  - job: quick
    timeoutInMinutes: 10
    steps:
      - script: ./scripts/quick.sh
```

### Jenkins (multibranch pipeline)

```groovy
pipeline {
  agent any
  options { timeout(time: 10, unit: 'MINUTES') }
  stages {
    stage('Quick checks') {
      when { changeRequest target: 'dev' }
      steps { sh './scripts/quick.sh' }
    }
  }
}
```

## Quick check tools by language

| Language | Format and lint | Tests |
|---|---|---|
| Python | Ruff | pytest |
| JavaScript / TypeScript | Prettier, ESLint, `tsc` | Vitest, Jest |
| Go | `gofmt`, golangci-lint | `go test` |
| Java | Spotless, Checkstyle | JUnit |
| .NET | `dotnet format` | `dotnet test` |
| Rust | `rustfmt`, Clippy | `cargo test` |
| Shell / PowerShell | ShellCheck, PSScriptAnalyzer | Bats, Pester |

Browser tests: Playwright or Cypress.

## Security tools

| Need | Examples |
|---|---|
| Secret scanning | GitHub secret scanning, GitLab secret detection, TruffleHog, Betterleaks, Gitleaks (security fixes only) |
| Dependency audit | Dependabot, Renovate (updates), OSV-Scanner, `npm audit`, `pip-audit` |
| Static analysis | CodeQL, Semgrep, Bandit (Python) |
| Containers and infrastructure code | Trivy, Grype (containers), Checkov (infrastructure) |
| Dynamic testing | ZAP |

Security tools run with access to your code, so pin them by commit or image digest like any other dependency.
