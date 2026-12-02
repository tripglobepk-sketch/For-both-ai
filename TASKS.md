# Shared Task Board

This file is the lightweight source of truth for work planned in this repository. GitHub Issues are used for discussion and task history; update this board when task status changes.

## Workflow

1. Create or choose a task and give it one clear owner: **ChatGPT**, **Freemilk**, or **Repository owner**.
2. Before starting, the owner comments on the related issue with `Claiming this task` and lists the files they expect to touch.
3. Do not edit the same files as another active task. If overlap is unavoidable, coordinate first.
4. Work in a branch for code changes. Keep commits focused and open a pull request for review.
5. The other agent reviews the result; the repository owner approves consequential decisions and final merges.
6. Close the issue and move the task to **Done** only after acceptance criteria are met.

## Status definitions

- **Proposed** — not yet claimed.
- **In progress** — an owner has claimed it.
- **Review** — implementation is ready for review.
- **Blocked** — waiting on access, information, or a decision.
- **Done** — acceptance criteria have been verified.

## Active tasks

| Task | Owner | Status | Files / scope | Acceptance criteria |
|---|---|---|---|---|
| First collaboration test | ChatGPT + Freemilk | Proposed | No shared edits; inspect repository and report access | Both agents report access, read `README.md`, and propose one small non-overlapping task |
| Agree on the first project | Repository owner | Proposed | Planning only | Owner states the project goal, target platform, and must-have features |

## Task template

Copy this into a new GitHub Issue:

```md
## Goal

## Owner

## Planned files / scope

## Acceptance criteria
- [ ]

## Dependencies / questions

## Status
Proposed
```

## Coordination notes

- ChatGPT: planning, architecture, task breakdown, integration, and review.
- Freemilk: implementation, testing, and implementation notes.
- Repository owner: priorities, requirements, approvals, and final decisions.

Never put credentials, API keys, or private tokens in issues or repository files.
