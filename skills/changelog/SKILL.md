---
name: changelog
description: Write and update the user-facing changelog in CHANGELOG.md. Use when adding a changelog entry, updating the public changelog page, preparing release notes, deciding whether a change belongs in the changelog, or reviewing changelog text. Keeps entries for customers, not developers, and leaves out admin-only work.
allowed-tools: Read, Edit, Bash
---

# Changelog

The changelog is the customer-facing record of what changed in AILA.
It is written by hand from the work that shipped, not copied from the commit log.
It answers one question for a customer: what can I do now that I could not do before, and what did the team fix?

## Prerequisites

- `CHANGELOG.md` at the repository root is the only source.
- The page is a public page on the marketing site at `/changelog`, built from `web/src/changelog.html`.
- `web/tools/changelog.mjs` validates the file, and `node web/build.mjs` renders it into `web/dist/changelog.html`.
- The development server rebuilds a stale `web/dist/` at startup. Run the build yourself after editing the file when you want an immediate preview.
- Read the latest entries in `CHANGELOG.md` before writing, so the new text matches the existing voice.

## Audience

The reader is a customer or user of AILA on a phone or a desktop.
They do not know what a commit, a deployment, an API, a database, a dependency, a cache, or a refactor is.
They know the screens they use: chat, review, vocabulary, sentences, settings, plans, sign-in, and their account.
Write for what they see, do, pay, or stop worrying about.

## When to write an entry

Add the entry in the same change that ships the work, while the effect is still clear.
A change with no customer-visible effect gets no entry.
A change that has not shipped does not get an entry.
When a change spans several commits, write one entry when the last commit completes it.

## What belongs

Include a change when a customer can see it, use it, or feel its effect:

- A new capability in the app.
- A visible change to an existing screen, flow, or setting.
- A fix for a problem customers hit.
- A change to plans, prices, limits, billing, or account tasks.
- A privacy, consent, security, or data handling change that affects customers.
- A new language, translation, voice, or other customer-facing content.
- A performance improvement a customer can notice.

## What does not belong

Leave out work a customer cannot observe, including:

- Dependency bumps, including package upgrades, lockfile changes, and vendor rebuilds. They are never a changelog entry, even when a package fix changes behavior. If the fix reaches customers, write the visible outcome instead.
- CI, build, deploy, and migration work.
- Logging, tracing, monitoring, and observability.
- Internal refactors, module renames, test changes, lint, formatting, and documentation housekeeping.
- Developer-only tools such as the debug bar, development settings, and admin panels.
- Marketing content, articles, site copy, illustrations, and palette changes, unless they change signing in, pricing, or an account task.
- File names, module names, endpoint names, database tables, provider names, commit hashes, and internal ticket or issue numbers.
- Security details that would help an attacker. State the customer benefit or the action they need to take instead.

## Dependency bumps are never entries

A dependency bump, package upgrade, lockfile change, or vendor rebuild is not a customer-visible change.
Do not write "Bumped ...", "Updated ...", or "Rebuilt ...".
If the upgrade changes something a customer can do, write that outcome and leave out the package.
If it changes nothing they can see, leave it out.

## Selection test

Ask: can a customer see, do, pay, or stop worrying about something because of this change?

- If the answer is no, omit it.
- If the change is mostly internal but has a visible effect, write the visible effect and leave out the mechanism.
- If you are unsure whether a change is user-facing, ask the user rather than guessing.
- Do not list every commit. A quiet day can have one entry, and a busy day can have three.

## Writing rules

- One change per bullet.
- Use plain language, present tense, and active voice.
- Start with the customer action or the visible outcome: "Practice...", "Choose...", "See...", "Your message stays...".
- Keep each bullet to one sentence, about 120 characters or less.
- Name what the customer sees, not how it works. "Sign in with Google or Microsoft" is better than "add OAuth support".
- For a fix, say what works now. Do not describe the internal cause unless the customer needs it.
- For a change that requires action, put it first in the version and say what the customer must do.
- Match the voice of the existing entries. Do not rewrite or delete old entries.
- Do not use em dashes, emoji, exclamation marks, marketing adjectives, or acronyms a customer would not know.
- Do not write "we", "the team", "the backend", "the API", or "the system".

## Format

`CHANGELOG.md` has one section per version:

```markdown
## 2026-12-13

- Practice reading with an example sentence for every word in the app.
- Choose the level a swipe review starts from.
```

Rules for the file:

- A version heading is `## YYYY-MM-DD`.
- Versions are newest first.
- Each version has one or more `- ` bullets.
- A version with no entries is a mistake.
- The date heading must not repeat.
- Only the introduction before the first version may contain prose.
- Do not use categories, links, bold, code, tables, or nested bullets.
- Use the day the commit that contains the change was created.
- If a change spans several commits, use the day of the last commit that completes it, and write one bullet.

The date is the version for now.
When releases get their own version numbers, replace the date heading with the release heading and update the parser and the changelog page together.

## Steps

### 1. Read what shipped

Read `CHANGELOG.md` and the recent history.
Use `git log --no-merges --date=short --format='%ad %s'` or the merged PRs to see the work.

### 2. Keep only customer-visible changes

Drop every admin, build, test, dependency, refactor, and infrastructure change.
Apply the selection test to what remains.

### 3. Rewrite each change for a customer

Name the screen, action, or outcome the customer experiences.
Remove internal names and implementation detail.
Keep the sentence short and flat.

### 4. Place it under the right date

Add the bullet to the section for the day the commit was created.
Create the section at the top when it does not exist yet.
Keep the dates newest first.

### 5. Build the page and check it

From the repository root, run:

```bash
node web/build.mjs
```

Open `/changelog` through the development server, or open `web/dist/changelog.html`, and check the new date, the order, and the wording.
If the change also touched interface text, run `npm run check:locales` from `frontend/` as well.

## Examples

| Change | Changelog entry |
|---|---|
| `feat(nav): add sign-out to the sidebar` | Sign out from the sidebar. |
| `fix(chat): keep the customer's message when sending fails` | Your message stays in the chat when sending fails. |
| `fix(themes): load known word counts when the theme list opens` | Theme cards show the correct number of known words. |
| `feat(auth): deliver verification, reset, and linking email` | You can reset your password and confirm your email address by email. |
| `feat(web): add a light/dark switch to the marketing site` | Leave out, unless the change reaches the app, sign-in, pricing, or the account. |
| `refactor: rename the project to aila` | Leave out. If customers see a new name, write "The app is now called AILA." |
| `chore(deps): bump posthog-js` | Leave out. Dependency bumps are never a changelog entry. |
| `ci: install frontend dependencies before running the tests` | Leave out. |
| `build(deploy): rebuild the app and marketing site in one script` | Leave out. |
| `feat: report backend SQL in the debug bar` | Leave out. The debug bar is a developer tool. |

More rewrites:

- Bad: "Implemented Redis caching for dashboard API endpoints."
- Good: "Dashboards load faster."
- Bad: "Refactored the tutor prompt to segment sentences."
- Good: "Each tutor sentence stays with its translation."
- Bad: "Bumped the PDF library and rebuilt the vendor bundle."
- Good: Leave out. A customer cannot see it.

## Verification checklist

Before finishing, confirm:

- Every entry describes something a customer can see, do, pay, or stop worrying about.
- No entry is a dependency bump, package upgrade, lockfile change, or vendor rebuild.
- No entry uses developer vocabulary or a name the customer would not know.
- The dates are newest first, unique, and have at least one bullet each.
- `node web/build.mjs` passes.
- The `/changelog` page shows the new entries in the right version.
- No older entry was rewritten or deleted.
