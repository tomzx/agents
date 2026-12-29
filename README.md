<h1 align="center">agents</h1>

<p align="center">
  <strong>A library of composable skills, agents, and conventions that teach agents how to perform repeatable software-engineering and knowledge-work tasks</strong>
</p>

<p align="center">
  <a href="./LICENSE"><img src="https://img.shields.io/github/license/tomzx/agents" alt="License"></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/format-Agent%20Skills-blue" alt="Agent Skills format"></a>
  <img src="https://img.shields.io/badge/content-Markdown%20skills-blue" alt="Markdown skills">
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20Windows-lightgrey" alt="Platform">
  <img src="https://img.shields.io/badge/skills-258-green" alt="Skill count">
</p>

## What

`agents` is a personal collection of reusable skills that teach agents how to perform repeatable software-engineering and knowledge-work tasks. It follows the open [Agent Skills](https://agentskills.io) format (originally developed by Anthropic), where each skill lives in its own directory under `skills/` as a self-contained `SKILL.md` with front matter metadata and step-by-step instructions. Because the format is standardized, these skills are portable across any compatible agent, including opencode, Claude Code, Cursor, Gemini CLI, GitHub Copilot, and the other clients listed on agentskills.io.

In a compatible agent, skills are discovered by name and description, loaded on demand via progressive disclosure, and invoked as slash commands (for example `/create-pr`, `/review-pr`, `/end-day`). They compose with one another, so a high-level skill like `/sdlc` orchestrates dozens of focused sub-skills into a full pipeline.

## Why

Prompting the same workflow by hand every session is slow, inconsistent, and easy to forget. Encoding a workflow as a skill turns a one-off conversation into a repeatable, reviewable, and incrementally improving capability. This repository exists to capture how work actually gets done, from triaging an issue to writing a PR to closing out the day, so the agent performs it the same way every time and the library gets better as workflows mature.

## Install

### Option 1: CLI Install (Recommended)

Use `npx skills` to install skills directly:

```bash
# Install all skills
npx skills add tomzx/agents

# Install specific skills
npx skills add tomzx/agents --skill create-pr review-pr

# List available skills
npx skills add tomzx/agents --list
```

### Option 2: Manual Clone

Clone the repository:

```bash
git clone https://github.com/tomzx/agents.git
cd agents
mkdir -p ~/.agents/skills
ln -s $(pwd)/agents/skills ~/.agents/skills
```

## Included

The library is organized into thematic groups covering the full software development lifecycle and surrounding knowledge work.

### SDLC Pipeline (orchestration)

| Skill | Purpose |
|-------|---------|
| `/sdlc` | Run the full lifecycle pipeline, from issue creation through learnings capture. |
| `/sdlc-status` | Display a progress dashboard for SDLC features from `.sdlc/` directory data. |
| `/propagate-changes` | Propagate a change through the artifact graph in both directions: update dependents, question premises. |
| `/initialize-sdlc-directory` | Bootstrap the `.sdlc/` directory structure in a project. |
| `/create-project` | Interview the user to populate `.sdlc/context/` for a new or empty project. |
| `/review-project` | Review project context files for completeness, consistency, clarity, and actionability. |
| `/sync-sdlc` | Analyze code and reconcile it with the `.sdlc/` directory. |
| `/update-sdlc-templates` | Update `.sdlc/templates/` with the latest canonical practices. |

### PDLC Pipeline (product lifecycle orchestration)

Wraps SDLC: decides whether and what to build (discovery, validation, strategy, definition), hands the how off to SDLC, then closes the loop with launch and measurement. Artifacts live under `.pdlc/`; every phase ends in a proceed/pivot/kill gate.

Only `/pdlc` is directly invocable. The remaining skills are **internal sub-skills** bundled under the `pdlc` skill at `skills/pdlc/skills/<name>/SKILL.md` (not discovered as slash commands); the orchestrator loads each by reading its file. They are listed below for reference.

| Skill | Purpose |
|-------|---------|
| `/pdlc` | Run the full product lifecycle loop, from discovery through measurement, with gates at every phase. (Only this one is a slash command.) |
| `pdlc-status` *(internal)* | Display a progress dashboard for initiatives from `.pdlc/` directory data. |
| `initialize-pdlc-directory` *(internal)* | Bootstrap the `.pdlc/` directory structure and populate templates. |
| `sync-pdlc` *(internal)* | Reconcile `.pdlc/` with current product reality; heal structure and detect drift. |
| `discover-problems` *(internal)* | Synthesize JTBD, interviews, and signals into solution-agnostic problem statements. |
| `research-market` *(internal)* | Size the market, map trends, segments, and timing. |
| `analyze-competition` *(internal)* | Map the competitive landscape and positioning gaps. |
| `frame-opportunities` *(internal)* | Build a scored opportunity-solution tree; feeds the Discover gate. |
| `map-assumptions` *(internal)* | List hypotheses and risks ranked by leverage. |
| `design-experiment` *(internal)* | Design the cheapest decisive test for the riskiest assumptions. |
| `run-experiment` *(internal)* | Execute the test and record a proceed/kill verdict against the pre-set threshold. |
| `define-vision` *(internal)* | Define product vision, target customer, and positioning. |
| `set-goals` *(internal)* | Define OKRs, success metrics, and mandatory guardrail metrics. |
| `build-roadmap` *(internal)* | Sequence initiatives across Now/Next/Later, aligned to goals. |
| `prioritize` *(internal)* | Rank the backlog with a transparent framework (RICE / WSJF). |
| `write-prd` *(internal)* | Write a PRD: problem, outcomes, success criteria, non-goals. |
| `define-acceptance` *(internal)* | Produce the acceptance contract that is the seam between PDLC and SDLC. |
| `prototype-ux` *(internal)* | Wireframes/prototype plus a lightweight usability test. |
| `plan-launch` *(internal)* | Launch readiness checklist, timeline, channels, rollback plan. |
| `craft-messaging` *(internal)* | Value prop, messaging house, and audience narratives. |
| `enable-teams` *(internal)* | Sales playbook, support runbook, internal enablement. |
| `set-pricing` *(internal)* | Pricing model, packaging, and tiers anchored to willingness-to-pay. |
| `spec-analytics` *(internal)* | Specify events, funnels, dashboards, and guardrails (guardrail-first). |
| `review-metrics` *(internal)* | Read actuals vs goals; produce a health report. |
| `synthesize-feedback` *(internal)* | Aggregate qualitative signal; feeds the iterate/sunset gate. |
| `run-retrospective` *(internal)* | Capture keep/stop/start; turn experience into durable knowledge. |
| `sunset-product` *(internal)* | Plan end-of-life: migration, comms, ramp-down. |
| `make-decision` *(internal)* | The gate mechanism — one reusable decision record at every transition. |
| `kill-initiative` *(internal)* | Explicitly stop an initiative and reallocate capacity. |
| `brief-stakeholders` *(internal)* | Exec summary, status update, or stakeholder map. |
| `audit-outcomes` *(internal)* | Trace shipped outcomes back to the original problem and metrics (PDLC backpropagation). |
| `manage-portfolio` *(internal)* | Assess health and balance across multiple initiatives. |

### Strategy & Goals

| Skill | Purpose |
|-------|---------|
| `/identify-feature-opportunities` | Analyze the software surface and signals to generate and rank new feature opportunities (bottom-up discovery feeding roadmap). |
| `/create-goals` | Define project objectives, key results, and KPIs the project aligns to. |
| `/review-goals` | Review goals for measurability, ownership, alignment, and focus. |
| `/create-roadmap` | Sequence initiatives across Now/Next/Later horizons, aligned to goals. |
| `/review-roadmap` | Review a roadmap for alignment, sequencing, focus, horizon discipline, and currency. |
| `/search-leads-notion` | Search and verify new outreach leads, deduplicate them, and add them to the Notion CRM. |

### Domain Modeling

| Skill | Purpose |
|-------|---------|
| `/create-domain-model` | Model an unfamiliar domain (entities, relationships, glossary, invariants) as a one-off. |
| `/review-domain-model` | Review a domain model for coverage, vocabulary, and invariant validity. |
| `/create-mermaid-visualization` | Create any Mermaid diagram (flowchart, sequence, class, ER, C4, gantt, mindmap, 30+ types) with type selection, syntax references, and validation. |
| `/create-svg-image` | Create hand-authored SVG diagrams and visualizations following a bundled style guide, with geometry math, renderer portability, and a validation loop. |

### Issue & Requirements

| Skill | Purpose |
|-------|---------|
| `/create-issue` | Create a GitHub issue with background, criteria, and time budget. |
| `/create-discussion` | Create a GitHub Discussion (for repos that route feature requests there) with background, criteria, and time budget. |
| `/create-issue-internal` | Create an internal issue as a local file in `~/.sdlc/<owner>/<repo>/internal-issues` instead of posting to GitHub. |
| `/create-placeholder-issue` | Promote a pending (p-prefixed) SDLC feature to an issue-driven one by creating a placeholder GitHub issue and renaming its directory. |
| `/review-issue` | Review an issue for completeness, clarity, and criteria quality. |
| `/create-requirements` | Draft a requirements document from a feature brief or issue. |
| `/create-cli-design` | Design the CLI surface (commands, options, exit codes, example sessions) for a feature with a CLI. |
| `/review-cli-design` | Review the CLI surface for consistency, usability, error handling, and convention fit. |
| `/review-requirements` | Review requirements for clarity, completeness, and testability. |
| `/qualify-issue` | Drive a Q&A loop with a reporter to gather enough information. |
| `/reproduce-issue` | Reproduce a bug reported in a GitHub issue. |
| `/fix-issue` | Orchestrate a bug fix from issue to PR. |
| `/check-duplicates` | Check for duplicate issues and existing fix PRs. |
| `/check-issue-status` | Determine whether an issue is already addressed in the code (features or bugs, any format). |
| `/check-issues-status` | Batch-check a repository, a user's issues, or a query for ones already addressed in the code. |
| `/trace-issues` | Build a traceability matrix tracing each issue to its PRs and to the code, and verify intents are still addressed in the current code. |
| `/check-linked-pr` | Detect a PR someone else linked to the current issue; offer continue, stop, or review. |
| `/triage-issue` | Classify and label a single GitHub issue. |
| `/triage-issues` | Classify and label incoming GitHub issues. |
| `/label-issue` | Add relevant labels to an issue based on its description. |
| `/prioritize-issues` | Score and rank a backlog by reach, impact, confidence, and effort. |
| `/configure-labels` | Configure the standard label set in a GitHub repository. |
| `/handle-issue-comment` | Reply to a comment on a GitHub issue. |

### Design & Research

| Skill | Purpose |
|-------|---------|
| `/create-needs-assessment` | Evaluate whether a proposed feature addresses a genuine need. |
| `/review-needs-assessment` | Review a needs assessment for evidence rigor and completeness. |
| `/create-feasibility` | Assess technical, financial, and operational viability. |
| `/review-feasibility` | Review a feasibility assessment for risk coverage and soundness. |
| `/create-existing-solutions` | Survey existing solutions and recommend adopt, extend, or build. |
| `/review-existing-solutions` | Review a solutions survey for rigor and soundness. |
| `/create-codebase-analysis` | Analyze code a feature will touch and assess changeability. |
| `/review-codebase-analysis` | Review a codebase analysis for coverage, accuracy, and rigor. |
| `/arxiv-article` | Download an arXiv article and return a structured summary. |
| `/arxiv-catchup` | Fetch new arXiv cs.AI papers since the last processed date. |

### Specifications & Plan

| Skill | Purpose |
|-------|---------|
| `/create-specifications` | Create a technical specification from requirements. |
| `/review-specifications` | Review a specification for ambiguities and missing information. |
| `/create-lifecycle` | Document how resources evolve over time (states, transitions, invariants, retention). |
| `/review-lifecycle` | Review a lifecycle document for completeness, consistency, and spec alignment. |
| `/create-mockups` | Create UI mockups (per-screen HTML wireframes), screens, states, and flows from a specification. |
| `/review-mockups` | Review mockups for coverage, usability, accessibility, and spec fidelity. |
| `/create-plan` | Create an implementation plan with phases, milestones, and risks. |
| `/review-plan` | Review a plan for completeness, feasibility, and risk coverage. |
| `/publish-plan` | Commit a plan to a branch and open a draft PR. |
| `/create-tasks-decomposition` | Decompose a plan into discrete, actionable tasks. |
| `/review-tasks-decomposition` | Review a task decomposition for granularity and clarity. |
| `/validate-assumptions` | Design and run minimal code experiments to verify risky technical assumptions before implementation. |
| `/review-assumption-validation` | Review an assumption validation report for completeness and experiment rigor. |

### Implementation & Testing

| Skill | Purpose |
|-------|---------|
| `/create-implementation` | Implement a feature following the specification and plan. |
| `/refactor-implementation` | Refactor the just-implemented change, adding only the abstractions and seams it needs (Feathers' techniques, minimum abstraction). |
| `/review-implementation` | Review implementation for correctness, quality, and spec alignment. |
| `/validate-implementation` | Capture visual proof on the branch and get user sign-off before opening a PR. |
| `/create-tests` | Create a test plan and test cases covering criteria and edge cases. |
| `/review-tests` | Review a test suite for coverage, quality, and maintainability. |
| `/create-test-skill` | Generate a project skill that documents its test levels, their setup, and run commands, and traces every run. |

### Change Reviews

| Skill | Purpose |
|-------|---------|
| `/review-cli-changes` | Review a CLI change for compatibility, consistency, and usability. |
| `/review-sdk-changes` | Review an SDK change for breaking changes and consumer ergonomics. |
| `/review-api-changes` | Review an API contract change for breaking changes and versioning. |
| `/review-db-changes` | Review a database migration for lock safety, reversibility, and data safety. |

### GitHub Pull Requests

| Skill | Purpose |
|-------|---------|
| `/create-pr` | Create a PR with a structured description linked to its issue, including the design decisions it implements. |
| `/review-pr` | Conduct a comprehensive code review of a PR. |
| `/create-pr-description` | Generate a PR description based on changes. |
| `/update-pr-description` | Update a PR description after new commits. |
| `/quick-pr-review` | Rapidly review and approve a PR to unblock others. |
| `/quick-pr-reviews` | Check all PRs where you are a requested reviewer. |
| `/review-pr-full` | Orchestrate a full review of a single PR (risk assessment, behavior change summary, adversarial review, and the conditional CLI/SDK/API/DB surface reviews in parallel with coverage, validate, verify, review), then build a guided HTML walkthrough for large PRs, skipping up-to-date steps. Accepts a precomputed plan to skip GitHub re-checks. |
| `/create-pr-walkthrough` | Build a self-contained HTML page that walks a reviewer through a large PR: reading order, annotated hunks, risks, and findings. |
| `/review-requested-prs` | Fan out full reviews (assess-pr-risk, summarize-behavior-changes, adversarial-pr-review, the conditional surface reviews, validate, verify, review, plus a guided walkthrough page for large PRs) across review-requested PRs, one `review-pr-full` session per PR. |
| `/handle-pr-comment` | Reply to a comment on a PR. |
| `/handle-pr-reviewer-feedback` | Respond to reviewer comments on your PR, implement or explain, then push. Owns the feedback contract and the analyze-only / execute modes. |
| `/triage-pr-feedback` | Orchestrate reviewer-feedback triage: scan your open PRs for new feedback, run `handle-pr-reviewer-feedback --analyze-only` per PR, then prompt for decisions and hand off execution; built to run on a 10-15 minute schedule. |
| `/handle-pr-author-feedback` | As the reviewer, verify the author's fixes address your comments; resolve fixed threads, reply on the rest. |
| `/learn-from-code-reviews` | Distill the code review feedback you received on your own PRs into cited, durable rules to consult before design and implementation. |
| `/handle-pr-ci` | Diagnose failing CI, fix, and confirm pass. |
| `/handle-failing-pr-ci` | List my open PRs' CI status, then fix failing CI across all of them in parallel, one `handle-pr-ci` session per PR. |
| `/resolve-pr-conflicts` | Resolve merge conflicts on all of the current user's PRs in parallel, one agent session per PR (reuses or creates a worktree). |
| `/merge-pr` | Check approval and CI, then merge and clean up. |
| `/prune-merged-worktrees` | Remove local worktrees (and branches) whose PR was merged, verified against GitHub instead of git ancestry. |
| `/validate-pr` | Judge whether the PR builds the right product (needs alignment, criteria soundness, scope). |
| `/verify-pr` | Verify conformance to acceptance criteria: traceability plus runtime proof (build, run, record demos). |
| `/assess-pr-risk` | Estimate a PR's risk and the confidence of that estimate, and recommend the next reviewer action. |
| `/summarize-behavior-changes` | Summarize what a PR changes behaviorally (before/after, consumers affected, breaking changes); runs in parallel with assess-pr-risk. |
| `/adversarial-pr-review` | Attack a PR adversarially: rank the most likely ways it breaks, then reproduce them with throwaway probes (`L3`/`L4`) and report `breaks`, `unproven`, or `holds`. |
| `/record-asciinema` | Record a terminal/CLI demo with asciinema and render to GIF/SVG. |
| `/record-playwright` | Capture web UI screenshots/video with Playwright driving Blood Browser across viewports. |
| `/deploy-pr` | Deploy merged changes, run smoke tests, verify rollback. |
| `/ghx` | Browse issues and PRs with local disk caching, and post inline review comments, thread replies, and stashes. |
| `/gh-stack` | Manage stacked PRs (create, push, submit, sync, rebase, merge) with the `gh stack` CLI extension. |
| `/github-post-attribution` | Format attribution footers for skill-generated posts. |
| `/attach-assets` | Upload files to a dedicated orphan branch and embed them in an issue or PR comment or description, keeping sensitive content off the default branch. |
| `/pr-review-send` | Send review comments to GitHub. |

### Documentation & Writing

| Skill | Purpose |
|-------|---------|
| `/create-documentation` | Create documentation following the Divio framework. |
| `/review-documentation` | Review docs for completeness, accuracy, clarity, and usability. |
| `/divio-documentation` | Comprehensive reference for writing in the Divio/Diataxis system. |
| `/setup-docs-site` | Scaffold a MkDocs site with Material theme and GitHub Actions. |
| `/sync-documentation` | Reconcile the `docs/` tree with code (stale refs, broken links, nav drift). |
| `/research-topic` | Research any topic, snapshot every visited page, and synthesize a structured document. |
| `/research-article` | Research a topic to map the state of the art and gather sources. |
| `/create-article-plan` | Plan a long-form article's argument and structure before writing it. |
| `/create-article` | Write a high-quality article for a given audience and sources. |
| `/create-article-image-prompt` | Generate 3-5 image prompts for an article, each with its exact placement. |
| `/review-article` | Review an article for accuracy, clarity, structure, and fit. |
| `/sync-articles` | Batch-revise articles into conformance via parallel `create-article` jobs, then verify links, front matter, style, and AI tags. |
| `/create-readme` | Generate a README with badges, feature list, and setup. |
| `/review-readme` | Review a README against its template, badges, and getting-started path. |
| `/changelog` | Write user-facing changelog entries: what to include, what to leave out, and how to word them. |
| `/write-recent-work-and-needs-article` | Write a personal status article about recent work and needs. |

### Communication & Empathy

| Skill | Purpose |
|-------|---------|
| `/what-they-need` | Reframe a message into the underlying need before responding. |
| `/create-message` | Improve a message by removing negative tone. |
| `/communication-guidelines` | Shared guidelines for concise, high-signal outbound communication (GitHub, Slack, email). |

### Observability & Telemetry

| Skill | Purpose |
|-------|---------|
| `/create-observability` | Define logging, metrics, tracing, and alerting for a feature. |
| `/review-observability` | Review an observability plan for completeness and alignment. |
| `/create-telemetry` | Define analytics events and success metrics for a feature. |
| `/review-telemetry` | Review a telemetry plan for completeness and measurability. |
| `/create-service-levels` | Define SLOs, SLIs, SLAs, and error budgets for a service. |
| `/review-service-levels` | Review SLOs for measurability, coverage, and policy soundness. |
| `/observe-production` | Check SLOs/SLIs, error rates, latency, and throughput. |

### Decisions & Learnings

| Skill | Purpose |
|-------|---------|
| `/create-decision` | Record an architectural decision with context and trade-offs. |
| `/review-decision` | Review a decision record for clarity and reasoning quality. |
| `/supersede-decision` | Mark a decision as superseded by a newer one. |
| `/create-assumption` | Record an assumption with its basis, risk, and validation plan. |
| `/review-assumption` | Review an assumption for specificity and risk assessment. |
| `/create-question` | Record an open question with context, answerer, impact, and needed-by date. |
| `/review-question` | Review a question for specificity and answerability; record its resolution. |
| `/create-learnings` | Capture learnings in a retrospective format. |
| `/review-learnings` | Review a learnings document for actionability and completeness. |
| `/devils-advocate` | Challenge an idea, plan, or decision by constructing the strongest case against it. |
| `/session-review` | End-of-session checklist for code quality and design concerns. |

### Code Quality Audits

| Skill | Purpose |
|-------|---------|
| `/audit-dependencies` | Audit dependencies for outdated versions and vulnerabilities. |
| `/audit-security` | Scan for code-level security vulnerabilities. |
| `/audit-observability` | Identify missing logging, metrics, tracing, and alerting. |
| `/audit-attention` | Audit time split between compounding and depreciating activities. |
| `/audit-sdlc` | Run multiple audits organized by the ISO/IEC 25010 quality model and produce a unified findings report. |
| `/identify-codebase-improvements` | Discover high-confidence codebase improvements that are not already tracked by a GitHub issue (ghx dedup). |
| `/identify-bugs` | Proactively find latent, verified bugs that are not already tracked by a GitHub issue (ghx dedup). |
| `/audit-functional-suitability` | ISO/IEC 25010 functional suitability: completeness, correctness, appropriateness. |
| `/audit-performance-efficiency` | ISO/IEC 25010 performance efficiency: time behavior, resource utilization, capacity. |
| `/audit-compatibility` | ISO/IEC 25010 compatibility: co-existence and interoperability. |
| `/audit-usability` | ISO/IEC 25010 usability: learnability, operability, user error protection, accessibility. |
| `/audit-reliability` | ISO/IEC 25010 reliability: fault tolerance, recoverability, availability (design-side). |
| `/audit-maintainability` | ISO/IEC 25010 maintainability: coupling, cycles, layering, plus an aggregated find-* scorecard. |
| `/audit-portability` | ISO/IEC 25010 portability: adaptability, installability, replaceability. |
| `/analyze-git-churn` | Identify high-churn files from git history. |
| `/analyze-test-coverage` | Analyze a changeset's test coverage: introduced tests, change coverage, and uncovered code. |
| `/find-code-duplication` | Find copy-pasted blocks and near-duplicate logic. |
| `/find-complexity-hotspots` | Find high cyclomatic complexity and deep nesting. |
| `/find-coverage-gaps` | Find files with missing or insufficient test coverage. |
| `/find-dead-code` | Find unused functions, classes, exports, and config keys. |
| `/find-documentation-gaps` | Find public APIs and modules lacking documentation. |
| `/find-type-gaps` | Find functions and modules missing type annotations. |
| `/review-skills` | Audit the skill directory for duplicates, broken references, and CLI drift. |

### Daily / Weekly / Monthly Cadence

| Skill | Purpose |
|-------|---------|
| `/start-day` | Open the workday grounded in yesterday's plan. |
| `/end-day` | Close the workday with summaries and next-day standup. |
| `/end-of-day-review` | Reflective review for alignment with goals. |
| `/end-of-day-summary` | Summarize GitHub and Slack activity for the day. |
| `/start-week` | Open the week with themes and outcomes. |
| `/end-week` | Summarize the week and run the attention audit. |
| `/end-of-week-review` | Reflective review covering goals, attention, and team health. |
| `/end-of-week-summary` | Summarize weekly Slack activity and action items. |
| `/start-month` | Open the month with a theme and outcomes. |
| `/end-month` | Close the month with summaries, action items, and thanks. |
| `/end-of-month-review` | Review OKR progress and strategic focus. |
| `/end-of-month-summary` | Summarize monthly GitHub and Slack activity. |
| `/what-to-demo` | Review notes to determine what to demo. |
| `/sprint-retro` | Generate a sprint retrospective. |
| `/summarize-meeting` | Produce a meeting summary from a transcript. |

### Slack Knowledge Bases

| Skill | Purpose |
|-------|---------|
| `/slackx` | Cache and read Slack threads, channel history, users, and channels via the `slackx` CLI. |
| `/post-slack-message` | Send a message to a Slack channel, with review-by-default and `--yes` for immediate send. |
| `/slack-resolve-threads` | Triage open Slack threads, mark resolved ones with a checkmark reaction. |
| `/slack-kb-channel` | Build a channel knowledge base for a given month. |
| `/slack-kb-individual` | Collect conversations a person participated in. |
| `/extract-colleague-decisions` | Extract the decisions colleagues made on a given day from their Slack messages. |
| `/stakeholder-announcement` | Draft and post structured infrastructure progress announcements to stakeholder channels. |
| `/create-slack-announcement` | Draft a Slack announcement with copy-paste-ready markdown formatting. |
| `/kb-organized-memory` | Build theme-organized knowledge from temporal memory files. |

### Memory & Automation

| Skill | Purpose |
|-------|---------|
| `/improve-autonomy` | Assess what would be needed to run the session autonomously. |
| `/automate-session` | Surface ways the workflow could have been automated. |
| `/improve-sessions` | Mine past sessions for friction patterns and recommend improvements. |
| `/identify-skill-gaps` | Find workflows not yet encoded as skills. |
| `/git-commit` | Generate a commit message from changes. |
| `/git-commit-staged` | Generate a commit message from staged changes. |
| `/sessions-memory` | Turn agentsview sessions into daily notes and PARA facts. |
| `/setup-agent-machine` | Build an AGENTS.md, path manifest, and directory indexes so agents know where to search. |
| `/sync-agent-machine` | Refresh agent machine indexes for stale, missing, and new directories. |
| `/index-directory` | Index one directory into a structured index file for agent lookup. |

### Developer Profiles

| Skill | Purpose |
|-------|---------|
| `/describe-colleague` | Profile a colleague from Slack and GitHub activity. |
| `/developer-trust-profile` | Manage a developer trust profile for a GitHub user. |
| `/initialize-developer-trust-profile` | Bootstrap a trust profile from recent PRs. |
| `/user-code-familiarity` | Build a familiarity profile from GitHub contributions. |

### Teams & Organizations

| Skill | Purpose |
|-------|---------|
| `/create-team-charter` | Author a team charter: purpose, vision, stakeholders, responsibilities, roles, operating norms, decision-making, and success metrics. |
| `/review-team-charter` | Review a team charter for completeness, boundary soundness, and ratifiability. |
| `/create-team-api` | Define a team's Team API (Team Topologies): team type, ownership boundaries, services, inputs, outputs, dependencies, and interaction modes. |
| `/review-team-api` | Review a Team API for ownership clarity, dependency accuracy, and interaction-mode soundness. |

### Repository & Tooling

| Skill | Purpose |
|-------|---------|
| `/onboard-repository` | Bootstrap SDLC, triaging, and standardization. |
| `/agent-tools` | Companion CLI suite (`devx agent-tools`) for CI, BigQuery data, experiments, Grokt code search, incidents, Observe observability, web, read-only Slack, Vault, and World navigation. |
| `/compare-skills` | Compare skill directories and identify practices to adopt. |
| `/create-skill` | Author a new skill by synthesizing the best of similar existing skills. |
| `/directory-to-spec` | Create a spec directory for code in the current directory. |
| `/sync-repository` | Keep SDLC, code, tests, and docs consistent. |
| `/worktrunk` | Guidance for Worktrunk CLI -- worktree management and hooks. |
| `/write-cli` | Read, create, update, sync, comment on, and delete Write.quick documents via the `write-cli` CLI. |
| `/agentic` | Drive the Agentic app via the `agentic` CLI: tasks, items, links, dependencies, the focus stack, worktrees, agent runs, sessions, and task context. |
| `/gws-pull-transcripts` | Pull Google Meet transcripts from Google Drive. |
| `/tuple-pull-transcripts` | Pull Tuple call transcripts from the local Tuple app. |
| `/vacation-handoff` | Generate a handoff covering deadlines and in-flight work. |

### Conventions

In addition to skills, the repository includes an `AGENTS.md` (symlinked as `CLAUDE.md`) that codifies house style for Python, prose, and commit hygiene, and is picked up automatically by opencode. Per-repository overrides live in `repositories/{owner}/{repository}/AGENTS.md` and are applied automatically without touching the target repository.

## Out of Scope

- A hosted product or web UI; this is a local configuration and prompt library consumed by any Agent Skills-compatible agent.
- Skills tied to a specific employer's proprietary systems; workflows are kept generic and config-driven.
- A universal prompt marketplace; the skills reflect one developer's workflows and opinions.

## Requirements

- [opencode](https://opencode.ai) (or Claude Code) to discover and run the skills.
- [gh CLI](https://cli.github.com) and [ghx](https://github.com/TomzxCode/ghx) for the GitHub issue and PR skills.
- [slackx](https://github.com/TomzxCode/slackx) for the Slack thread/channel skills.
- A Unix-like shell (Linux or macOS) for the shell-based skills; Windows works via WSL.
- Optional API credentials for Slack, Google Workspace, and arXiv skills (see `.env.example`).

## Getting Started

Once linked, skills appear as slash commands. Try a few:

```bash
# Start the SDLC orchestrator at a specific phase
/sdlc create-issue

# Open the workday
/start-day

# Review a pull request
/review-pr 42
```

To add your own skill, create a new directory under `skills/` with a `SKILL.md` containing front matter (`name`, `description`) and a body of steps, then re-run opencode. Use `/create-readme` to bootstrap documentation and `/review-skills` to audit the library for duplicates and broken references.

## License

The code is licensed under the [MIT license](http://choosealicense.com/licenses/mit/). See [LICENSE](LICENSE).
