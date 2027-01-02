# Work tracking framework

Two things to track, in any system: **work items** and the **groups** that hold them.

**Related:** delivery sequence phases 1, Intake, and 4, Plan ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](Standard_PRD_Template.md) · [RTM](requirements_traceability.md) · [branch and CI policy](branch-and-ci-policy.md)

## Terms

| Framework term | Means | GitHub | Jira | Another system |
|---|---|---|---|---|
| **Work item** | One piece of work | Issue | Work item, such as Feature or Bug | {{}} |
| **Type** | What kind of work it is | Label on the issue | Work type | {{}} |
| **Group** | A set of related work items | Milestone | Epic | {{}} |

GitHub uses one thing, the issue, and tells kinds apart with labels. Jira has a separate work type for each kind.

## Examples

| Work | GitHub | Jira |
|---|---|---|
| A software feature | Issue labeled `feature` | Feature |
| A defect | Issue labeled `bug` | Bug |
| A set of features and bugs | Milestone holding the issues | Epic holding the features and bugs |

## Rules

- Every work item has one type.
- Every work item title starts with the item's own ID: `#12: Export report as CSV` (GitHub), `PROJ-12: Export report as CSV` (Jira). The tracker assigns the ID, so add it to the title right after creating the item.
- A work item belongs to one group at most. A group holds many work items.
- A group has a stated goal and is done when its work items are done or moved out.
- A work item says what is wanted and when it is done. Split it if it does not fit one pull request.
- Add a type only when it changes how the work is handled.

## Work item content

```markdown
**Type:** {{feature / bug}}
**Wanted:** {{what and why}}
**Done when:**
- [ ] {{acceptance criterion}}
**Requirements:** {{REQ-NNN}}
**Group:** {{milestone or epic}}
```

## Using another system, or moving between them

1. Fill in the "Another system" column: its work item, its way of marking a type and its way of grouping.
2. If it has no types, use a tag or a title prefix. If it has no groups, use a tag for each group.
3. When moving, create the groups first, then the work items. Put the new ID in each title, keep the old ID in the item's description and update the [RTM](requirements_traceability.md).
