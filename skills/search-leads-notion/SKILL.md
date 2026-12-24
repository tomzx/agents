---
name: search-leads-notion
description: Search the web for new prospective outreach leads, qualify and deduplicate them, and add them to the project's Notion CRM data source. Use when the user says /search-leads-notion, "find more leads", "search for new leads", "search leads and add them to Notion", "update the lead list with new contacts", "find more teachers/creators/communities", or wants a regular lead research batch imported into Notion.
allowed-tools: Bash(ntn:*, curl:*, python3:*), Read, Write, Edit, WebFetch, WebSearch, Glob, Grep
argument-hint: "[count] [focus or category] [--dry-run]"
---

TODAY=!`date +%Y-%m-%d`

# Search Leads and Add to Notion

Find new qualified outreach leads for the current product, verify that they are active and reachable, deduplicate them against the existing Notion CRM, and add one Notion page per new lead.
The bundled `scripts/import_leads.py` validates each row, checks duplicates by email, website host, YouTube handle, and normalized name, and creates the Notion pages with the CRM properties and page body.
Notion is the lead source of truth; keep staging files under `/tmp/opencode/` and do not maintain a second persistent list in the repository unless the user asks.

## Prerequisites

- The `ntn` Notion CLI is authenticated and available on PATH.
- Always run `ntn` with `NOTION_KEYRING=0`, because this environment cannot use the OS keychain.
- The target data source ID is known.
  - AILA CRM data source: `43bd56c7-f967-810e-80f9-000b57fa7cef`.
  - AILA CRM owner: Tom R, `457df66f-19e3-4902-88f1-c1ebb8301362`.
  - Pass `--data-source-id` or set `NOTION_CRM_DATA_SOURCE_ID` for another CRM.
  - Pass `--owner-id` or set `NOTION_CRM_OWNER_ID` for another owner.
- Read the project's current positioning, claims, and lead rules before researching.
  - For AILA, read `marketing/acquisition/facts.md`, `marketing/acquisition/strategy.md`, and `marketing/acquisition/playbook.md` if present.
  - Use only claims in `facts.md` for any message or hook text; do not invent emails, audience numbers, reviews, or results.
- The skill directory is the directory containing this `SKILL.md`; use `$SKILL_DIR/scripts/import_leads.py` below.
- The user wants a batch of new leads, or a standing rule for a regular batch.

## Steps

### 1. Set the batch spec

Default to **30 qualified new leads** unless the user names a different count or focuses on one category.
Write the spec down before searching:

- Target profile: who is connected to potential future users of the product.
  - For AILA: active individual Mandarin teachers and small tutor practices, YouTube/podcast/newsletter creators, high-SEO Chinese-learning blogs and resource sites, and small local schools or academies.
- Prioritize high subscriber counts, strong SEO sites, or an owned audience that can recommend the tool.
- Require recent activity in 2024 or later, ideally in the last 12 months, with dated evidence.
- Require a public inquiry email or a clear public contact form or profile route; prefer a public email.
- Exclude existing CRM contacts and everyone already in the current batch.
- Disqualify direct product competitors and low-fit organizations:
  - App/software competitors, course subscription platforms, tutoring marketplaces, and large school chains or companies.
  - Keep them only if the user asks to document screened contacts.
  - When kept, set `disqualified=true`, use the matching `disqualification_reason`, and assign the matching lead type (`App / software`, `Course platform`, `Marketplace`, or `School / academy`).
- Never send email, post in a community, or join a server in this skill.
- Do not update an existing Notion page's stage, owner, notes, or score unless the user explicitly asks.

### 2. Export the existing CRM exclusions

Run from the project workspace:

```bash
NOTION_KEYRING=0 python3 "$SKILL_DIR/scripts/import_leads.py" \
  --data-source-id "${NOTION_CRM_DATA_SOURCE_ID:-43bd56c7-f967-810e-80f9-000b57fa7cef}" \
  --export-existing "/tmp/opencode/crm-existing-$(date +%F).csv"
```

Give researchers the export path and tell them to exclude existing names, domains, emails, and YouTube handles.
The export also helps reviewers see current coverage by `Lead type` and `Stage`.

### 3. Search in parallel by category

Use parallel research agents or separate searches for distinct categories, for example teachers, YouTube creators, blogs/resources, podcasts/newsletters, and schools.
Each researcher returns rows in this CSV schema:

`name,contact_name,company,platform,url,audience_size,inquiry_email,contact_route,hook,recent_activity,score,lead_type,disqualified,disqualification_reason,next_step,notes,checked_on`

Researcher instructions:

- Verify every URL directly with `curl`, `WebFetch`, or a site page. Do not rely only on search snippets.
- Verify activity with a dated signal: sitemap `lastmod`, blog or newsletter date, YouTube RSS upload date, podcast date, recent social post, or current site metadata.
- Reject stale entries whose latest activity is older than 2024 or that look abandoned.
- Capture the evidence in `recent_activity`, not just "active".
- Find a public email from the site, channel About page, contact page, or public show notes.
- If no email exists, record the contact form or public profile URL in `contact_route`, set `inquiry_email` to `N/A`, and do not guess an address.
- Use one-sentence hooks that state what the target offers or publishes, without unsupported claims.
- Score 1 to 5:
  - 5: large or high-authority audience, strong SEO or subscriber base, active, clear contact route, direct fit.
  - 4: solid active audience, relevant, public email.
  - 3: smaller or niche, still active and reachable.
  - 1 to 2: stale, vague, weak fit, or no usable contact route; omit unless the user wants them documented.
- Assign one lead type: `Teacher / tutor`, `Creator / media`, `Blog / resource`, `School / academy`, `App / software`, `Course platform`, or `Marketplace`.
- Do not write repository files; return a CSV path such as `/tmp/opencode/leads-<category>-<date>.csv`.

Useful search patterns:
- Teachers and small schools: `"Mandarin tutor" "contact"`, `"Chinese tutor" "HSK" "email"`, city or country variants.
- Creators: YouTube search and channel RSS, podcasts, newsletters, membership sites.
- SEO resources: `"learn Chinese blog"`, `"HSK resources"`, `"Chinese grammar guide"`, graded readers, character resources.
- Verify YouTube subscriber counts and latest uploads from the channel page or RSS feed.

### 4. Combine, screen, and deduplicate

Merge the category CSVs into one staging CSV under `/tmp/opencode/`.
Before import:

- Remove duplicate organizations across categories, including a website and its YouTube channel appearing as two rows; merge stronger contact and activity details into one row.
- Exclude every lead already in the CRM export, matching by email, website host, YouTube handle, and normalized brand name.
- Recheck each row's `lead_type` against the current qualification rules.
- Keep the requested number of qualified rows; drop low-scoring or unverified rows first.
- Set `checked_on` to today's date.
- Leave `next_step` blank unless the user asks for a specific task; the importer sets a safe default.
- If the user asked to retain disqualified contacts, include them with `disqualified=true`, a valid reason, and a matching lead type; otherwise omit them.

### 5. Validate against Notion with a dry run

```bash
NOTION_KEYRING=0 python3 "$SKILL_DIR/scripts/import_leads.py" \
  "/tmp/opencode/new-leads-$(date +%F).csv" \
  --dry-run \
  --report "/tmp/opencode/lead-import-dry-run-$(date +%F).json"
```

Check the report:
- `validation_errors` must be empty.
- `skipped_duplicates` should only contain genuinely existing contacts or batch duplicates.
- `validated_new_leads` should match the requested count, or explain why not.
- `failed` must be empty.

Fix the staging CSV and repeat until validation passes and the new row count is expected.

### 6. Import into Notion

```bash
NOTION_KEYRING=0 python3 "$SKILL_DIR/scripts/import_leads.py" \
  "/tmp/opencode/new-leads-$(date +%F).csv" \
  --report "/tmp/opencode/lead-import-$(date +%F).json"
```

The importer creates each page in the data source with:
- `Deal` as page title, plus `Contact name`, `Company`, `Email`, `Website`, `Score`, `Lead type`, `Disqualified`, and optional `Disqualification reason`.
- `Source: Outbound`, `Stage: Not contacted`, and `Owner` set to the configured owner.
- A page body containing contact details, hook, recent activity, checked date, and notes.

The importer skips duplicates and adapts to partial failures; rerun the same command to finish safely if a page creation fails.
It only creates new pages and never edits existing contacts.

### 7. Verify and report

- Confirm `existing_crm_contacts_after` equals the current count before plus created pages.
- Spot-check one or two created pages with `NOTION_KEYRING=0 ntn pages get <page_id>`.
- Report created, skipped, invalid, and failed counts, plus page IDs or URLs.
- Report any screened but excluded competitors or stale leads in one short line.
- Do not commit files unless the user asks.

## Output Format

Return a short markdown report:

```markdown
## Lead Search: <date>

- Requested: <n> leads for <focus>
- Found and validated: <n>
- Created in Notion: <n>
- Skipped duplicates: <n>
- Validation errors: <n>
- Failed imports: <n>
- CRM contacts: <before> -> <after>

### Created leads
| Name | Lead type | Score | Email | Page |
|------|-----------|-------|-------|------|
| ... | ... | ... | ... | ... |

### Excluded or flagged
- ...
```

## Example Usage

**Scenario 1: Regular weekly update for AILA**

```text
/search-leads-notion 30 active Chinese teachers and creators
```

The skill exports the existing Notion CRM, runs category searches in parallel, rejects stale and duplicate domains, validates 30 new rows with a dry run, imports them into the AILA CRM, spot-checks the created pages, and reports the counts.

**Scenario 2: Dry run for review**

```text
/search-leads-notion 20 teachers --dry-run
```

The skill researches and deduplicates 20 rows, runs `import_leads.py --dry-run`, returns the validated report and staging CSV path, and creates no Notion pages.

**Scenario 3: Include screened competitors**

```text
/search-leads-notion 25 creators and apps, keep disqualified ones too
```

The skill includes app developers and course platforms with `disqualified=true` and a valid reason instead of dropping them, then imports the qualified rows for active outreach and the disqualified rows for reference.
