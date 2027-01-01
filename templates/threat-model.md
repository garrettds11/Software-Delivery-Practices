# Threat model template

Finds what can go wrong before it is built. Use it when the project handles money, personal data or access for others. Fix times and security checks are in the [code security template](code-security.md).

## Steps

1. Draw the [data flow](data-flow.md).
2. For each flow that crosses a trust boundary, and for each data store and process, ask the six questions below.
3. Record each real threat with a severity and a response.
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

## Worked examples

### Password reset

For the password reset data flow. The severities are examples.

[![Data flow diagram: password reset](../diagrams/data-flow-password-reset.svg)](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/data-flow-password-reset.svg)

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

| ID | Flow or element | Category | What can go wrong | Severity | Response | Control |
|---|---|---|---|---|---|---|
| T1 | F1 | Spoofing | Passwords are guessed or reused from another breach | High | fix | Limit attempts and offer MFA |
| T2 | F4 | Elevation of privilege | A stolen or planted session ID gives access | High | fix | New ID at sign-in, protected cookie, expiry |
| T3 | F5 | Spoofing | Signing out clears the cookie but the session still works | Medium | fix | Delete the session on the server |

### MFA enrollment

For the [enrollment data flow](data-flow.md#mfa-enrollment).

| ID | Flow or element | Category | What can go wrong | Severity | Response | Control |
|---|---|---|---|---|---|---|
| T1 | F1 | Elevation of privilege | Someone with a stolen session adds their own authenticator | High | fix | Ask for the password again and email the owner |
| T2 | Account database | Information disclosure | A copied database reveals authenticator secrets | High | fix | Encrypt secrets with a key kept elsewhere |
| T3 | F6 | Spoofing | A one-time code is guessed | Medium | fix | Limit attempts |
