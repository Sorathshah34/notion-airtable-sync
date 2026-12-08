# Notion → Airtable Sync (Python)
A Python ETL script that reads tasks from the Notion REST API using pagination, transforms them, and upserts them into Airtable, which makes it idempotent. It respects rate limits with exponential backoff, supports a dry-run mode, is covered by unit tests, and keeps secrets in environment variables.


A Python ETL script that syncs tasks from a Notion database into an Airtable table.
It is safe to run repeatedly: existing rows are **updated**, never duplicated.

## Features
- **Extract:** reads every task from Notion with pagination (100 per request)
- **Transform:** flattens Notion's nested properties into clean columns
- **Load:** upserts into Airtable in batches of 10, matched on `Notion ID`
- **Retries** with exponential backoff on rate limits (429) and server errors (5xx)
- **`--dry-run`** mode to preview changes without writing anything
- Config validation, logging and unit tests (pytest)

## How it works
```
Notion API ──► extract ──► transform ──► upsert ──► Airtable API
```

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # then fill in your tokens
```

**Airtable table columns:** Task Name, Notion ID, Status (single select), Priority (single select),
Due Date (date), Notes (long text), Notion URL (url)

## Usage
```bash
python sync.py --dry-run   # preview only
python sync.py             # run the sync
pytest -v                  # run the tests
```

## Project structure
| File | Job |
|---|---|
| `config.py` | Loads and validates `.env` |
| `http_utils.py` | HTTP requests with retries |
| `notion_api.py` | Extract from Notion |
| `transform.py` | Transform to Airtable rows |
| `airtable_api.py` | Upsert into Airtable |
| `sync.py` | Command-line entry point |
