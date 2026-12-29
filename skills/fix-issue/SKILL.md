---
name: fix-issue
description: Orchestrate a bug fix from issue to PR by delegating to reproduce-issue, create-implementation, validate-implementation, and create-pr.
allowed-tools: Bash(gh:*, git:*, ghx:*, ~/.agents/scripts/get-env:*), Read, Write, Edit, Glob, Grep
argument-hint: "<issue-number> [repository]"
---

# Fix Issue

Orchestrates a bug fix from issue to PR by delegating to specialized skills:

1. **`check-duplicates`** -- search for duplicate issues and existing fix PRs
2. **`reproduce-issue`** -- fetch the issue, create a worktree, reproduce the bug, record a "before" video of the defect, post results
3. **`create-implementation`** -- write a regression test, implement the fix, verify tests pass
4. **`validate-implementation`** -- replay the before-command on the fixed code to capture a comparable "after" recording, then present the before/after pair for user sign-off before any PR is opened
5. **`create-pr`** -- push the branch and open a pull request, embedding the pre-captured before/after pair in a side-by-side section

The before recording (and the manifest naming the demonstration command/URL) flows from `reproduce-issue` to `validate-implementation` via `/tmp/<owner>/<repo>/<issue-id>/`.
`validate-implementation` replays the same command/URL on the fixed code so the two recordings are directly comparable, then writes `captured-proof.json`, which `create-pr` consumes.
Recording happens before PR creation, at human-review time, so the user can confirm the fix before it is posted.

If duplicates are found or reproduction fails, the workflow stops at the relevant step.

## Prerequisites

- Apply the shared SDLC conventions in `skills/sdlc/references/shared.md`.
- If no argument is provided, target the issue from `$ISSUE_NUMBER` (and `$REPO`).
- `gh` CLI authenticated with write access to the target repository
- A GitHub issue number describing a bug
- Git worktree support (`git worktree` available)
- Read any files present under `.sdlc/context/` and apply any artifact style rules found there

## Workflow

```
/check-duplicates
        |
        v
Duplicates found?
   /          \
 No             Yes
  |              |
  v              v
/reproduce-      Stop
issue            (comment posted)
        |
        v
Reproduced?
   /          \
 Yes            No
  |              |
  v              v
Record before   Stop
(video + manifest (comment posted)
 to /tmp/<owner>/<repo>/<issue-id>/)
        |
        v
/create-implementation
        |
        v
/validate-implementation
(replays before-command on fixed code,
 captures after, presents pair, gets sign-off)
        |
        v
/create-pr
(embeds pre-captured before/after pair)
        |
        v
Done (PR ready for review)
```

## Steps

### 1. Check for duplicates

Invoke `check-duplicates` with the same issue number and repository:

```
/check-duplicates $ISSUE_NUMBER $REPO
```

This skill handles:
- Searching for duplicate issues
- Checking for existing fix PRs
- Checking if the issue is already assigned

If duplicates or existing PRs are found, `check-duplicates` posts a comment and stops.
Do not proceed to step 2.

### 2. Reproduce the issue

Invoke `reproduce-issue` with the same issue number and repository:

```
/reproduce-issue $ISSUE_NUMBER $REPO
```

This skill handles:
- Fetching the issue details
- Creating a git worktree on a fix branch
- Analyzing the codebase
- Attempting reproduction
- Recording a **before** video of the bug (asciinema for CLI, Blood Browser via Playwright for web UI) and writing a manifest to `/tmp/<owner>/<repo>/<issue-id>/`
- Posting reproduction results as a comment on the issue

If the bug cannot be reproduced, `reproduce-issue` posts a comment and stops.
Do not proceed to step 3.

After `reproduce-issue` creates the worktree, `.sdlc/state.yml` is initialized with `current_phase: reproduce`.
Update it to `current_phase: implementation` before invoking `create-implementation`, to `current_phase: validate-implementation` before invoking `validate-implementation`, and to `current_phase: pr` before invoking `create-pr`.

### 3. Implement the fix

Invoke `create-implementation` in the worktree directory:

```
/create-implementation
```

Provide context about the bug and reproduction findings.
The implementation must:

1. Write a **regression test** first that demonstrates the bug (it should fail).
2. Run the regression test to confirm it fails.
3. Implement the minimal fix to make the test pass.
4. Run the full test suite to confirm no regressions.
5. Run linting and type checking.
6. Make atomic commits:
   - First commit: `test: add regression test for #<issue-number>`
   - Subsequent commits: `fix: <description> (#<issue-number>)`

If the fix is non-trivial (e.g., requires design changes, schema migrations, multi-component coordination), stop and suggest using the full SDLC pipeline:

```
/sdlc requirements
```

### 4. Validate the fix on the branch

Invoke `validate-implementation` with the issue number and repository:

```
/validate-implementation $REPO $ISSUE_NUMBER
```

This skill handles:
- Detecting the before manifest at `/tmp/<owner>/<repo>/<issue-id>/proof-manifest.txt` (written by `reproduce-issue`)
- Replaying the same demonstration command/URL on the fixed code to capture a comparable **after** recording
- Writing `/tmp/<owner>/<repo>/<issue-id>/captured-proof.json` (`mode: bugfix-pair`)
- Presenting the before/after pair to the user for visual sign-off before any PR is opened

If the user reports the fix is wrong or incomplete, do not proceed to `create-pr`; route back to `create-implementation`.
If recording tools are unavailable, `validate-implementation` reports `tools-missing` and `create-pr` will open without inline proof.

### 5. Create the pull request

Invoke `create-pr` with the issue number and repository.
`create-pr` decides whether to create the PR on GitHub via the `should-post-to-github` script; otherwise it drafts the description:

```
/create-pr $REPO $ISSUE_NUMBER
```

This skill handles pushing the branch and opening a structured PR.
It reads `/tmp/<owner>/<repo>/<issue-id>/captured-proof.json` (written by `validate-implementation`) and embeds the listed before/after assets in a Before / After section of the PR body.
If no manifest exists (tools were unavailable or the surface was unclassifiable), the pair is omitted and the PR opens with the standard sections.
`create-pr` never captures recordings itself.
If `should-post-to-github` disables posting, it drafts the PR description and shows it for review without creating the PR.

## Failure Modes

| Mode | Response |
|---|---|
| **Cannot reproduce** | `reproduce-issue` handles this; workflow stops |
| **Fix is non-trivial** | Escalate to the full SDLC pipeline at `requirements` |
| **Multiple root causes** | Fix the primary cause, file follow-up issues for secondary causes |
| **Fix breaks other tests** | Resolve before proceeding to `create-pr` |

## Outcome

If `$OUTCOME_YAML` is set, emit `verdict: approved` there per `skills/sdlc/references/shared.md` once the `fix/` PR is opened.
If no PR was opened (reproduction failed, blocked, or it escalates to the full pipeline), omit the file.

## Example Usage

**Scenario 1: Reproducible bug**
```
/fix-issue 42 owner/myrepo
```
Reproduces issue #42, records the crash (before), implements null check fix with regression test, validates the fix on the branch by capturing the after recording and getting user sign-off, then submits a PR embedding the Before / After visual section.

**Scenario 2: Cannot reproduce**
```
/fix-issue 15
```
`reproduce-issue` cannot trigger the bug, posts a comment asking for details, stops.

**Scenario 3: Complex bug**
```
/fix-issue 88
```
Reproduces issue #88 but fix requires schema migration across 3 services.
Stops and suggests `/sdlc requirements`.

## Next Step

After the PR is created, use `/handle-pr-ci` if CI is failing, `/handle-pr-reviewer-feedback` to address reviewer comments, and `/merge-pr` once CI is green and the PR is approved.
Run `/create-learnings` after the fix is merged to capture what was learned.
