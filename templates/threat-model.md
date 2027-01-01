# Threat model template

Finds what can go wrong before it is built. Use it when the project handles money, personal data or access for others. Fix times and security checks are in the [code security template](code-security.md).

**Related:** delivery sequence phase 3, Design ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [data flow](data-flow.md) · [API design](api.md) · [code security](code-security.md) · [work tracking](work-tracking.md) · [testing](testing.md)

## Steps

1. Draw the [data flow](data-flow.md).
2. For each flow that crosses a trust boundary, and for each data store and process, ask the six STRIDE questions below, one for each letter of the name.
3. Record each real threat with a severity and a response, and mark it on a copy of the data flow. The table is the record; the drawing shows where the risk sits.
4. Turn each fix into a work item and a test.
5. Update the model when you add an external entity, a data store or a flow across a boundary.

| STRIDE category | Ask |
|---|---|
| **Spoofing** | Can someone pretend to be another user or system? |
| **Tampering** | Can data be changed on the way or at rest? |
| **Repudiation** | Can someone deny an action because nothing recorded it? |
| **Information disclosure** | Can someone see what they should not? |
| **Denial of service** | Can someone make it unavailable or run up cost? |
| **Elevation of privilege** | Can someone do more than they are allowed to? |

## Template

**Scope:** {{feature or system}} · **Data flow:** {{link}} · **Owner:** {{person}} · **Last reviewed:** {{date}}

| ID | Flow or element | Category | What can go wrong | Severity | Response (fix, accept) | Control or reason | Work item | Status |
|---|---|---|---|---|---|---|---|---|
| T1 | {{F1}} | {{category}} | {{threat}} | {{level}} | {{response}} | {{control}} | {{ID}} | {{open, done}} |

Only a person may accept a risk. An accepted risk has a reason, an owner and a review date. Do not put an unfixed vulnerability in a public repository or work item.

## Tools

A tool can draw the model and suggest threats. The table above is enough without one. Check current support and license before choosing. The last column says whether an AI agent or script can work with the tool without its graphical editor.

| Tool | How you work | Agent can drive it |
|---|---|---|
| [OWASP Threat Dragon](https://owasp.org/projects/threat-dragon) | Draw the data flow and list threats on it, in a free web or desktop app | Partly: edit the JSON model; command line exports a PDF |
| Microsoft Threat Modeling Tool | Draw and generate threats, on Windows | Not checked |
| OWASP pytm | Describe the system in Python; it generates the diagram and threats | Yes: see the starter below |
| Threagile | Describe the system in YAML; it applies risk rules | Yes: command line or Docker (not tested here) |

### pytm starter

[`threat-model-password-reset.py`](../diagrams/threat-model-password-reset.py) is the password reset data flow below, written for pytm. From the `diagrams` folder, on Linux or macOS with [Graphviz](https://graphviz.org/) installed:

```sh
pip install pytm==1.4.1
python3 threat-model-password-reset.py --dfd | dot -Tpng -o dfd.png
python3 threat-model-password-reset.py --json findings.json
```

pytm's findings are candidates, not a review. This starter declares no controls, so it returns dozens, many of them generic. Do not paste them into the threat table: keep the ones that apply to your design, and add the ones pytm misses.

## Worked examples

### Password reset

For the password reset data flow. The severities are examples.

[![Threat model diagram: password reset](../diagrams/threat-model-password-reset.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/threat-model-password-reset.svg)

Spec: [`threat-model-password-reset.yaml`](../diagrams/threat-model-password-reset.yaml).

| ID | Flow or element | Category | What can go wrong | Severity | Response | Control |
|---|---|---|---|---|---|---|
| T1 | F1 | Information disclosure | The reply shows whether an address has an account | Medium | fix | Same reply and similar timing either way |
| T2 | F1 | Denial of service | Repeated requests flood a mailbox and raise email cost | Medium | fix | Rate limit by address and by source |
| T3 | F6 | Elevation of privilege | A token is guessed or reused to take over an account | Critical | fix | Long random token that expires and works once |
| T4 | Account database | Information disclosure | A copied database gives usable reset tokens | High | fix | Store only a hash of the token |
| T5 | F4 | Spoofing | A forged request header makes the link point to another site | High | fix | Build the link from a configured address |
| T6 | Web app | Repudiation | Nobody can tell when or from where a password changed | Low | fix | Log the event, never the token or password |

### Sign-in and sign-out

For the [sign-in data flow](data-flow.md#sign-in-and-sign-out).

[![Threat model diagram: sign-in and sign-out](../diagrams/threat-model-sign-in.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/threat-model-sign-in.svg)

Spec: [`threat-model-sign-in.yaml`](../diagrams/threat-model-sign-in.yaml).

| ID | Flow or element | Category | What can go wrong | Severity | Response | Control |
|---|---|---|---|---|---|---|
| T1 | F1 | Spoofing | Passwords are guessed or reused from another breach | High | fix | Limit attempts and offer MFA |
| T2 | F4 | Elevation of privilege | A stolen or planted session ID gives access | High | fix | New ID at sign-in, protected cookie, expiry |
| T3 | F5 | Spoofing | Signing out clears the cookie but the session still works | Medium | fix | Delete the session on the server |

### MFA enrollment

For the [enrollment data flow](data-flow.md#mfa-enrollment).

[![Threat model diagram: MFA enrollment](../diagrams/threat-model-mfa-enrollment.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/threat-model-mfa-enrollment.svg)

Spec: [`threat-model-mfa-enrollment.yaml`](../diagrams/threat-model-mfa-enrollment.yaml).

| ID | Flow or element | Category | What can go wrong | Severity | Response | Control |
|---|---|---|---|---|---|---|
| T1 | F1 | Elevation of privilege | Someone with a stolen session adds their own authenticator | High | fix | Ask for the password again and email the owner |
| T2 | Account database | Information disclosure | A copied database reveals authenticator secrets | High | fix | Encrypt secrets with a key kept elsewhere |
| T3 | F6 | Spoofing | A one-time code is guessed | Medium | fix | Limit attempts |
