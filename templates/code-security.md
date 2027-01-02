# Code security template

The security checks a project needs, and where they sit in the [branch and CI gates](branch-and-ci-policy.md). Hardening the continuous integration (CI) jobs (permissions, pinned actions, secrets) is covered in section 10 of that policy.

[![Security finding lifecycle](../diagrams/security-finding-lifecycle.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/security-finding-lifecycle.svg)

Spec for agents: [`security-finding-lifecycle.yaml`](../diagrams/security-finding-lifecycle.yaml).

**Related:** delivery sequence phases 4 to 6, and 8, Operate ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [branch and CI policy](branch-and-ci-policy.md) · [threat model](threat-model.md) · [CI and tool examples](ci-and-tool-examples.md) · [RTM](requirements_traceability.md)

## Baseline for every project

| Check | Catches | When | GitHub example | Blocks a merge |
|---|---|---|---|---|
| **Secret scanning** | Keys and passwords in code | Before push, and on the whole history once | Secret scanning with push protection | Any finding |
| **Dependency audit** | Known vulnerabilities in packages | Each change to dependencies, and weekly | Dependabot, dependency review | {{high and critical}} |
| **Static application security testing (SAST)** | Unsafe patterns in your own code | Each pull request | Code scanning with CodeQL | New {{high and critical}} |
| **Security review** | Design and logic flaws that tools miss | Changes to sign-in, permissions, input handling, data or cryptography | Review on the pull request | Open findings |

Add when they apply:

| Add | When the project |
|---|---|
| Container and infrastructure scanning | Ships images or infrastructure code |
| Dynamic application security testing (DAST) | Runs as a web application or API |
| [Threat model](threat-model.md) | Handles money, personal data or access for others |

Outside GitHub, or where a feature is not in your plan, run an equivalent tool by command. On GitHub, many of these are free for public repositories; private ones may need the paid Secret Protection or Code Security products.

## Rules

- No secrets, real personal data or production credentials in code, tests, logs or work items.
- A leaked secret is revoked and replaced first, then removed. Deleting it from the code is not enough.
- A finding is fixed, or accepted in writing with a reason, an owner and a review date. Do not switch a check off to pass.
- New dependencies are checked for need, maintenance and license, and their versions are locked.
- Do not describe an unfixed vulnerability in a public work item. Report it privately.
- Agents may fix findings. Only a person may accept a risk or dismiss a finding.

## Fix times

| Severity | Fix within |
|---|---|
| Critical | {{2 days}} |
| High | {{2 weeks}} |
| Medium | {{next release}} |
| Low | {{when convenient}} |

## Set up

- [ ] `SECURITY.md` says how to report a vulnerability privately
- [ ] Baseline checks run, and block as above
- [ ] Each check was tried with something it should catch
- [ ] Security requirements have `REQ-NNN` IDs in the [RTM](requirements_traceability.md)

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/): common web application risks (2025 edition)
- [OWASP ASVS](https://owasp.org/projects/asvs): testable application security requirements (5.0.0)
- [NIST SSDF, SP 800-218](https://doi.org/10.6028/NIST.SP.800-218): secure development practices (1.1)
