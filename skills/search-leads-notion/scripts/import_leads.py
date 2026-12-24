#!/usr/bin/env python3
"""Validate, deduplicate, and import search leads into the Notion CRM."""

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_DATA_SOURCE_ID = os.environ.get(
    "NOTION_CRM_DATA_SOURCE_ID", "43bd56c7-f967-810e-80f9-000b57fa7cef"
)
DEFAULT_OWNER_ID = os.environ.get(
    "NOTION_CRM_OWNER_ID", "457df66f-19e3-4902-88f1-c1ebb8301362"
)

LEAD_TYPES = {
    "Teacher / tutor",
    "Creator / media",
    "Blog / resource",
    "School / academy",
    "App / software",
    "Course platform",
    "Marketplace",
}
DISQUALIFICATION_REASONS = {
    "App / software competitor",
    "Course platform / competitor",
    "Tutoring marketplace",
    "Large school / company",
}
REASON_TO_TYPE = {
    "App / software competitor": "App / software",
    "Course platform / competitor": "Course platform",
    "Tutoring marketplace": "Marketplace",
    "Large school / company": "School / academy",
}
GENERIC_HOSTS = {
    "youtube.com",
    "youtu.be",
    "discord.gg",
    "blogspot.com",
    "wordpress.com",
    "wixsite.com",
    "squarespace.com",
    "github.io",
    "netlify.app",
}
BRAND_STOPWORDS = {
    "learn",
    "learning",
    "chinese",
    "mandarin",
    "with",
    "the",
    "online",
    "class",
    "classes",
    "school",
    "academy",
    "language",
    "study",
    "podcast",
    "blog",
    "official",
    "studio",
    "tutor",
    "tutors",
    "course",
    "courses",
    "community",
    "resources",
    "resource",
    "center",
    "centre",
}


def run_ntn(args, input_text=None, retries=6):
    env = dict(os.environ, NOTION_KEYRING="0")
    last = ""
    for attempt in range(retries):
        proc = subprocess.run(
            ["ntn"] + args,
            input=input_text,
            text=True,
            capture_output=True,
            env=env,
        )
        if proc.returncode == 0:
            return proc.stdout
        last = (proc.stderr or proc.stdout).strip()
        if attempt + 1 < retries:
            time.sleep(min(15, 2 * (attempt + 1)))
    raise RuntimeError(f"ntn {' '.join(args[:3])} failed after {retries} tries: {last[:500]}")


def plain_text(items):
    return "".join(item.get("plain_text", "") for item in (items or []))


def query_all_existing(data_source_id):
    pages = []
    cursor = None
    while True:
        args = ["datasources", "query", data_source_id, "--limit", "100", "--json"]
        if cursor:
            args += ["--start-cursor", cursor]
        data = json.loads(run_ntn(args))
        pages.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
        if not cursor:
            break
    return pages


def normalize_email(value):
    value = (value or "").strip().lower()
    if value in ("", "n/a", "none", "-"):
        return ""
    return value


def normalize_url_parts(url):
    raw = (url or "").strip()
    if not raw or not raw.startswith(("http://", "https://")):
        return "", None
    parsed = urlparse(raw)
    host = parsed.netloc.lower().removeprefix("www.")
    if host in ("youtube.com", "youtu.be"):
        path = parsed.path.strip("/").lower()
        return host, ("yt:" + path) if path else None
    if host == "discord.gg":
        path = parsed.path.strip("/").lower()
        return host, ("discord:" + path) if path else None
    return host, ("host:" + host) if host else None


def normalize_name(name):
    value = (name or "").lower()
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", value)
    words = [word for word in value.split() if word not in BRAND_STOPWORDS]
    compact = "".join(words)
    return compact if len(compact) >= 3 else ""


def existing_keys_from_page(page):
    props = page.get("properties", {})
    title = plain_text((props.get("Deal") or {}).get("title", []))
    email = normalize_email((props.get("Email") or {}).get("email"))
    website = ((props.get("Website") or {}).get("url") or "").strip()
    company = plain_text((props.get("Company") or {}).get("rich_text", []))
    host, url_key = normalize_url_parts(website)
    keys = set()
    if email:
        keys.add("email:" + email)
    if url_key:
        keys.add(url_key)
    name_key = normalize_name(title or company)
    if name_key:
        keys.add("name:" + name_key)
    return keys


def row_keys(row):
    keys = set()
    email = normalize_email(row.get("inquiry_email") or row.get("email"))
    if email:
        keys.add("email:" + email)
    _, url_key = normalize_url_parts(row.get("url"))
    if url_key:
        keys.add(url_key)
    name_key = normalize_name(row.get("name") or row.get("company"))
    if name_key:
        keys.add("name:" + name_key)
    return keys


def row_key_values(row):
    email = normalize_email(row.get("inquiry_email") or row.get("email"))
    host, url_key = normalize_url_parts(row.get("url"))
    name_key = normalize_name(row.get("name") or row.get("company"))
    return {
        "email": email,
        "host": host,
        "url_key": url_key or "",
        "name_key": name_key,
        "keys": sorted(row_keys(row)),
    }


def load_rows(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("leads", data.get("rows", []))
        return [dict(item) for item in data]
    return [dict(item) for item in csv.DictReader(io.StringIO(text))]


def parse_bool(value):
    if isinstance(value, bool):
        return value
    text = str(value or "").strip().lower()
    return text in {"1", "true", "yes", "y"}


def parse_score(value):
    if value in (None, ""):
        return None
    score = float(value)
    if score != int(score) or not 1 <= int(score) <= 5:
        raise ValueError("score must be an integer from 1 to 5")
    return int(score)


def clean_text(value):
    return str(value or "").strip()


def validate_and_normalize(row, index):
    name = clean_text(row.get("name") or row.get("deal"))
    if not name:
        raise ValueError(f"row {index}: name is required")
    url = clean_text(row.get("url") or row.get("website"))
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"row {index} ({name}): url must start with http:// or https://")
    email = normalize_email(row.get("inquiry_email") or row.get("email"))
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError(f"row {index} ({name}): invalid email {email!r}")
    score = parse_score(row.get("score"))
    if score is None:
        raise ValueError(f"row {index} ({name}): score is required")
    disqualified = parse_bool(row.get("disqualified"))
    reason = clean_text(row.get("disqualification_reason") or row.get("reason"))
    lead_type = clean_text(row.get("lead_type"))
    if disqualified:
        if reason not in DISQUALIFICATION_REASONS:
            raise ValueError(
                f"row {index} ({name}): disqualified row needs a valid disqualification_reason"
            )
        if not lead_type:
            lead_type = REASON_TO_TYPE[reason]
        if lead_type not in LEAD_TYPES:
            raise ValueError(f"row {index} ({name}): invalid lead_type {lead_type!r}")
    else:
        if reason:
            raise ValueError(
                f"row {index} ({name}): disqualified is false but disqualification_reason is set"
            )
        if lead_type not in LEAD_TYPES:
            raise ValueError(
                f"row {index} ({name}): lead_type must be one of {sorted(LEAD_TYPES)}"
            )
        if lead_type in {"App / software", "Course platform", "Marketplace"}:
            raise ValueError(
                f"row {index} ({name}): {lead_type} must be marked disqualified with a reason"
            )
    normalized = {
        "name": name,
        "contact_name": clean_text(row.get("contact_name")),
        "company": clean_text(row.get("company")) or name,
        "platform": clean_text(row.get("platform")),
        "url": url,
        "audience_size": clean_text(row.get("audience_size")),
        "inquiry_email": email,
        "contact_route": clean_text(row.get("contact_route")) or email,
        "hook": clean_text(row.get("hook")),
        "recent_activity": clean_text(row.get("recent_activity")),
        "score": score,
        "lead_type": lead_type,
        "disqualified": disqualified,
        "disqualification_reason": reason,
        "next_step": clean_text(row.get("next_step")),
        "notes": clean_text(row.get("notes")),
        "checked_on": clean_text(row.get("checked_on")),
    }
    if not normalized["recent_activity"]:
        raise ValueError(f"row {index} ({name}): recent_activity evidence is required")
    if not normalized["hook"]:
        raise ValueError(f"row {index} ({name}): hook is required")
    if not normalized["contact_route"]:
        raise ValueError(f"row {index} ({name}): email or contact_route is required")
    return normalized


def make_markdown(row, checked_on):
    score = row["score"]
    reason_line = row["disqualification_reason"] or "None"
    next_step = row["next_step"]
    if not next_step:
        next_step = (
            "Do not contact; disqualified lead."
            if row["disqualified"]
            else "Review outreach angle and draft message."
        )
    lines = [
        "---",
        "title: " + json.dumps(row["name"]),
        "---",
        "",
        "# Lead details",
        "",
        "- **Contact name:** " + (row["contact_name"] or "Not recorded"),
        "- **Company:** " + row["company"],
        "- **Email:** " + (row["inquiry_email"] or "Not recorded"),
        "- **Website:** " + row["url"],
        "- **Platform:** " + (row["platform"] or "Not recorded"),
        "- **Audience:** " + (row["audience_size"] or "Not published"),
        "- **Contact route:** " + row["contact_route"],
        "- **Score:** " + str(score),
        "- **Lead type:** " + row["lead_type"],
        "- **Disqualified:** " + ("Yes" if row["disqualified"] else "No"),
        "- **Disqualification reason:** " + reason_line,
        "- **Next step:** " + next_step,
        "- **Checked on:** " + checked_on,
        "",
        "## Why they fit",
        "",
        row["hook"],
        "",
        "## Recent activity",
        "",
        row["recent_activity"],
    ]
    if row["notes"]:
        lines += ["", "## Notes", "", row["notes"]]
    lines.append("")
    return "\n".join(lines)


def build_properties(row, owner_id, checked_on):
    next_step = row["next_step"]
    if not next_step:
        next_step = (
            "Do not contact; disqualified lead."
            if row["disqualified"]
            else "Review outreach angle and draft message."
        )
    props = {
        "Deal": {"title": [{"text": {"content": row["name"]}}]},
        "Contact name": {
            "rich_text": (
                [{"text": {"content": row["contact_name"]}}]
                if row["contact_name"]
                else []
            )
        },
        "Company": {"rich_text": [{"text": {"content": row["company"]}}]},
        "Website": {"url": row["url"]},
        "Source": {"select": {"name": "Outbound"}},
        "Stage": {"status": {"name": "Not contacted"}},
        "Score": {"number": row["score"]},
        "Lead type": {"select": {"name": row["lead_type"]}},
        "Disqualified": {"checkbox": row["disqualified"]},
        "Next step": {"rich_text": [{"text": {"content": next_step}}]},
        "Owner": {"people": [{"id": owner_id}]},
    }
    if row["inquiry_email"]:
        props["Email"] = {"email": row["inquiry_email"]}
    if row["disqualified"]:
        props["Disqualification reason"] = {
            "select": {"name": row["disqualification_reason"]}
        }
    return {"properties": props}


def create_page(row, data_source_id, owner_id, checked_on, sleep_s):
    markdown = make_markdown(row, checked_on)
    created = json.loads(
        run_ntn(
            ["pages", "create", "--parent", f"data-source:{data_source_id}", "--json"],
            input_text=markdown,
        )
    )
    page_id = created["id"]
    props_body = build_properties(row, owner_id, checked_on)
    run_ntn(
        [
            "api",
            f"v1/pages/{page_id}",
            "-X",
            "PATCH",
            "--data",
            json.dumps(props_body),
        ]
    )
    time.sleep(sleep_s)
    return {
        "name": row["name"],
        "page_id": page_id,
        "url": created.get("url", ""),
        "email": row["inquiry_email"],
    }


def export_existing(pages, path):
    fields = [
        "Deal",
        "Contact name",
        "Company",
        "Email",
        "Website",
        "Lead type",
        "Disqualified",
        "Stage",
        "Score",
    ]
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for page in pages:
            props = page.get("properties", {})
            deal = plain_text((props.get("Deal") or {}).get("title", []))
            if not deal:
                continue
            lead_type = ((props.get("Lead type") or {}).get("select") or {}).get("name", "")
            stage = ((props.get("Stage") or {}).get("status") or {}).get("name", "")
            writer.writerow(
                {
                    "Deal": deal,
                    "Contact name": plain_text(
                        (props.get("Contact name") or {}).get("rich_text", [])
                    ),
                    "Company": plain_text(
                        (props.get("Company") or {}).get("rich_text", [])
                    ),
                    "Email": (props.get("Email") or {}).get("email") or "",
                    "Website": (props.get("Website") or {}).get("url") or "",
                    "Lead type": lead_type,
                    "Disqualified": parse_bool(
                        (props.get("Disqualified") or {}).get("checkbox")
                    ),
                    "Stage": stage,
                    "Score": (props.get("Score") or {}).get("number"),
                }
            )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="CSV or JSON file of new leads")
    parser.add_argument("--data-source-id", default=DEFAULT_DATA_SOURCE_ID)
    parser.add_argument("--owner-id", default=DEFAULT_OWNER_ID)
    parser.add_argument("--checked-on", default=dt.date.today().isoformat())
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--export-existing", metavar="PATH")
    parser.add_argument("--report", metavar="PATH")
    parser.add_argument("--sleep", type=float, default=0.15)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()

    pages = query_all_existing(args.data_source_id)
    existing_keys = set()
    for page in pages:
        existing_keys.update(existing_keys_from_page(page))
    existing_count = sum(
        1
        for page in pages
        if plain_text((page.get("properties", {}).get("Deal") or {}).get("title", []))
    )
    if args.export_existing:
        exported = export_existing(pages, args.export_existing)
        print(f"Exported {existing_count} existing CRM contacts to {exported}")
        if not args.input:
            return

    if not args.input:
        parser.error("input CSV/JSON is required unless --export-existing is used")

    raw_rows = load_rows(args.input)
    if args.limit:
        raw_rows = raw_rows[: args.limit]
    normalized = []
    seen_in_batch = {}
    skipped = []
    errors = []
    for index, raw in enumerate(raw_rows, 2):
        try:
            row = validate_and_normalize(raw, index)
        except Exception as exc:
            errors.append(str(exc))
            continue
        keys = row_keys(row)
        collision = sorted(keys & existing_keys)
        batch_collision = None
        for key in keys:
            if key in seen_in_batch:
                batch_collision = (key, seen_in_batch[key]["name"])
                break
        if collision or batch_collision:
            skipped.append(
                {
                    "name": row["name"],
                    "email": row["inquiry_email"],
                    "url": row["url"],
                    "reason": "existing CRM duplicate" if collision else "duplicate within batch",
                    "keys": collision or [batch_collision[0]],
                    "matched": (batch_collision[1] if batch_collision else None),
                }
            )
            continue
        for key in keys:
            seen_in_batch[key] = row
        normalized.append(row)

    report = {
        "input_rows": len(raw_rows),
        "existing_crm_contacts_before": existing_count,
        "validated_new_leads": len(normalized),
        "skipped_duplicates": skipped,
        "validation_errors": errors,
        "dry_run": args.dry_run,
        "created": [],
        "failed": [],
    }

    if not args.dry_run:
        for row in normalized:
            try:
                report["created"].append(
                    create_page(
                        row,
                        args.data_source_id,
                        args.owner_id,
                        row["checked_on"] or args.checked_on,
                        args.sleep,
                    )
                )
                print(f"created: {row['name']}", flush=True)
            except Exception as exc:
                report["failed"].append({"name": row["name"], "error": str(exc)[:500]})
                print(f"failed: {row['name']}: {exc}", file=sys.stderr, flush=True)

    report["existing_crm_contacts_after"] = (
        existing_count if args.dry_run else existing_count + len(report["created"])
    )

    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(
        {
            "input_rows": report["input_rows"],
            "existing_crm_contacts_before": report["existing_crm_contacts_before"],
            "validated_new_leads": report["validated_new_leads"],
            "skipped_duplicates": len(skipped),
            "validation_errors": len(errors),
            "dry_run": args.dry_run,
            "created": len(report["created"]),
            "failed": len(report["failed"]),
            "existing_crm_contacts_after": report["existing_crm_contacts_after"],
        },
        indent=2,
    ))
    if errors:
        for error in errors:
            print("validation error:", error, file=sys.stderr)
    if errors or report["failed"] or skipped:
        if skipped:
            print("skipped duplicates:", json.dumps(skipped, ensure_ascii=False), file=sys.stderr)
    if errors or report["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
