# Pros and Cons of This Project

A simple, honest look at what this **Notion → Airtable sync** does well, and where it has limits.

---

## ✅ Pros

| Pro | Why it matters |
|---|---|
| **No duplicates (upsert)** | Rows are matched on `Notion ID`, so running it again updates rows instead of copying them |
| **Safe to run again and again** | The same input always gives the same result (idempotent) |
| **Reads all tasks** | Pagination means it works for 5 tasks or 5,000 |
| **Handles busy APIs** | Retries with exponential backoff on rate limits (429) and server errors (5xx) |
| **Stays within limits** | Sends 10 rows per request and waits between requests |
| **Secrets are safe** | Tokens live in `.env` / GitHub Secrets, never in the code or on GitHub |
| **Clear error messages** | Missing settings and API errors are logged with the exact reason |
| **Dry-run mode** | `--dry-run` shows what would change without touching Airtable |
| **Tested** | Unit tests check the transform logic; GitHub runs them before every sync |
| **Clean structure** | One file per job, so it's easy to read and change |
| **Runs by itself** | GitHub Actions runs it every 15 minutes, even when the laptop is off |
| **Free** | Notion, Airtable (free plan) and GitHub Actions cost nothing at this size |

---

## ❌ Cons (limits)

| Con | What it means | How it could be improved |
|---|---|---|
| **Not real-time** | Changes appear in Airtable only on the next run (up to 15 min) | Use Notion webhooks + a small web server |
| **GitHub schedules can be late** | Free scheduled runs are "best effort" and can be delayed or skipped | Trigger the workflow from an external scheduler (e.g. cron-job.org) |
| **One-way only** | Edits made in Airtable are not sent back to Notion, and can be overwritten | Add a second sync direction with conflict rules |
| **Deletions are not synced** | Deleting a task in Notion doesn't delete its Airtable row | Delete Airtable rows whose Notion ID no longer exists |
| **Syncs everything every time** | All tasks are read and sent on each run, even unchanged ones | Only fetch tasks edited since the last run (`last_edited_time` filter) |
| **Column names are fixed in code** | Renaming a column in Notion or Airtable breaks or empties that field | Move the column mapping into a config file |
| **Limited field types** | Only title, text, select, status and date are handled | Add people, checkbox, number, multi-select, etc. |
| **No alerts except email** | Failures only show as a GitHub email | Send alerts to Slack or another channel |

---

## In one sentence

> A reliable, safe and free one-way sync for small to medium Notion databases. For real-time or two-way syncing, it would need webhooks and conflict handling.
