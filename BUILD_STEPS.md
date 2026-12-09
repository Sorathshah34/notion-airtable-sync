# How This Project Was Built — Step by Step

A short guide to building this **Notion → Airtable sync** from zero, in the same order it was built.

**The idea:** a Python script reads tasks from a Notion database, cleans the data,
and writes it into an Airtable table — automatically, every 15 minutes.
This pattern is called **ETL**: **E**xtract → **T**ransform → **L**oad.

```
Notion  ──►  Extract  ──►  Transform  ──►  Load  ──►  Airtable
             (read)        (clean)         (upsert)
```

---

## Part 1 — Setup and Extract (read from Notion)

### Step 1: Create the project folder and virtual environment
```powershell
mkdir my-notion-sync
cd my-notion-sync
python -m venv .venv
.venv\Scripts\activate
pip install requests python-dotenv
```
- A **virtual environment** (`.venv`) keeps this project's packages separate from other projects.
- `requests` sends HTTP requests to APIs. `python-dotenv` reads secrets from a `.env` file.

### Step 2: Create a Notion database
In Notion, create a page with a **Table – Full page** database called **Tasks** with these columns:
`Name` (title), `Status` (status), `Priority` (select), `Due Date` (date), `Notes` (text).
Add 5 sample tasks.

### Step 3: Create a Notion integration (get a token)
1. Go to **notion.so/profile/integrations** → **New integration** → copy the **Internal Integration Secret**.
2. Open the Tasks database → **••• → Connections → add your integration**
   (without this, the API can't see the database).
3. Copy the **database ID** — the 32 characters in the database URL before `?v=`.

### Step 4: Keep secrets in `.env` and hide them from git
`.env`:
```
NOTION_TOKEN=your_notion_token
NOTION_DATABASE_ID=your_database_id
```
`.gitignore`:
```
.env
.venv/
__pycache__/
```
- **Never** write tokens directly in the code. The code reads them with `os.getenv("NOTION_TOKEN")`.

### Step 5: First request to Notion
- Send `POST https://api.notion.com/v1/databases/{DATABASE_ID}/query`
  with headers `Authorization: Bearer <token>` and `Notion-Version: 2022-06-28`.
- **Status 200** = it works. **401** = wrong/missing token. **404** = wrong ID or database not connected.

### Step 6: Read ALL tasks (pagination)
- Notion returns at most **100 results per request**.
- Loop: while `has_more` is true, send the next request with `start_cursor = next_cursor`.

---

## Part 2 — Transform (clean the data)

### Step 7: Flatten Notion's nested data
Notion returns deeply nested JSON. Example for Priority:
```json
"Priority": {"type": "select", "select": {"name": "High"}}
```
We only want `"High"`. Three small functions do this:
- `plain_text()` — joins Notion's text pieces into one string.
- `read_property()` — gets the simple value based on the type (title, select, status, date).
- `task_to_fields()` — turns one Notion page into one flat row:
  `Notion ID, Task Name, Status, Priority, Due Date, Notes, Notion URL`.

Archived (deleted) pages are skipped.

---

## Part 3 — Load (write to Airtable)

### Step 8: Create the Airtable base and table
Base **Task Sync**, table **Tasks**, with columns named **exactly**:

| Column | Type |
|---|---|
| Task Name | Single line text (rename the first column) |
| Notion ID | Single line text |
| Status | Single select |
| Priority | Single select |
| Due Date | Date |
| Notes | Long text |
| Notion URL | URL |

Column names are case-sensitive. A mismatch gives `422 UNKNOWN_FIELD_NAME`.

### Step 9: Create an Airtable token
1. **airtable.com/create/tokens** → scopes `data.records:read` + `data.records:write` → access: the **Task Sync** base.
2. Copy the **Base ID** from the base URL (starts with `app`).
3. Add to `.env`:
```
AIRTABLE_TOKEN=your_airtable_token
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_NAME=Tasks
```

### Step 10: Upsert into Airtable
- Send `PATCH https://api.airtable.com/v0/{BASE_ID}/{TABLE}` in **batches of 10** (Airtable's limit).
- `performUpsert` with `fieldsToMergeOn: ["Notion ID"]` → existing rows are **updated**, new ones **created**.
- `typecast: true` → Airtable creates new Status/Priority options automatically.
- `time.sleep(0.25)` → stays under Airtable's limit of 5 requests per second.

**Result:** 1st run → `5 created`. 2nd run → `0 created, 5 updated` (no duplicates = **idempotent**).

---

## Part 4 — Make it professional

### Step 11: Split the code into files (one job per file)

| File | Job |
|---|---|
| `config.py` | Loads `.env` and stops with a clear message if a setting is missing |
| `http_utils.py` | Sends requests with **retries** (429 / 5xx) and **exponential backoff** (1s, 2s, 4s, 8s) |
| `notion_api.py` | **Extract** — reads all tasks with pagination |
| `transform.py` | **Transform** — Notion pages → Airtable rows |
| `airtable_api.py` | **Load** — upserts rows in batches of 10 |
| `sync.py` | Entry point: config → extract → transform → load, with logging |

### Step 12: Add a dry-run mode
```powershell
python sync.py --dry-run
```
Shows what *would* be sent, without changing Airtable. Safe for testing.

### Step 13: Add unit tests
`tests/test_transform.py` tests the transform functions with a **fake Notion page** (no internet, no tokens).
```powershell
pip install pytest
pytest -v        # 5 passed
```
`pytest.ini` tells pytest where the tests are and lets them import the project files.

### Step 14: Add `requirements.txt`, `.env.example` and `README.md`
- `requirements.txt` — the packages (`requests`, `python-dotenv`, `pytest`), installed with `pip install -r requirements.txt`.
- `.env.example` — the setting names **without** values, so others know what to fill in.
- `README.md` — what the project does and how to run it.

---

## Part 5 — Upload to GitHub

### Step 15: First push
```powershell
git init
git add .
git status          # check: .env and .venv must NOT be listed
git commit -m "Notion to Airtable sync with retries, dry-run and tests"
git remote add origin https://github.com/<your-username>/notion-airtable-sync.git
git branch -M main
git push -u origin main
```
If GitHub has changes you don't have (e.g. you edited the README on the website),
the push is rejected → run `git pull --rebase`, then `git push`.

---

## Part 6 — Automate it with GitHub Actions

### Step 16: Add the workflow
File `.github/workflows/sync.yml` tells GitHub to, on a schedule:
download the code → install Python → install packages → run the tests → run `python sync.py`.

- `cron: "7,22,37,52 * * * *"` → every 15 minutes, at quiet minutes
  (the busy `:00/:15/:30/:45` minutes are more often delayed).
- `workflow_dispatch` → adds a **Run workflow** button for manual runs.

### Step 17: Add the secrets to GitHub
**Settings → Secrets and variables → Actions → New repository secret**, once per setting:
**Name** = the part before `=` in `.env`, **Secret** = only the value after `=` (no quotes, no spaces).

### Step 18: Check the result
**Actions** tab → click a run → **sync** → **Run the sync** → look for:
```
INFO  Fetched 6 tasks from Notion
INFO  Done! 1 created, 5 updated.
```
Note: free GitHub schedules are **best effort** — runs can be late or skipped.
For guaranteed timing, use an external scheduler or Notion webhooks.

---

## Problems we hit (and the fixes)

| Problem | Cause | Fix |
|---|---|---|
| Files created inside `.venv` | Wrong folder in VS Code | Keep project files in the main folder; `.venv` only holds packages |
| `401` from Notion | `os.getenv()` got a value instead of a name, so it returned `None` | `os.getenv("NOTION_TOKEN")` — always the **name** |
| `422 UNKNOWN_FIELD_NAME: "Task Name"` | Airtable's first column was still called `Name` | Rename the column exactly |
| `git push` rejected (fetch first) | README edited on GitHub | `git pull --rebase`, then `git push` |
| Actions: `401 AUTHENTICATION_REQUIRED` from Airtable | Airtable token secret pasted wrong | Paste only the token value into the secret again |
| Scheduled runs hours late | GitHub schedules are best effort; new schedules start slowly | Use quiet cron minutes, or an external trigger |

---

## Key terms

| Term | In one line |
|---|---|
| **ETL** | Extract → Transform → Load: move data from one system to another |
| **REST API** | Programs talk over HTTP: send a request to a URL, get JSON back |
| **Pagination** | Get data page by page (Notion: 100 per page) |
| **Upsert** | Update if it exists, insert if it doesn't |
| **Idempotent** | Running it again gives the same result — no duplicates |
| **Rate limiting** | APIs allow only so many requests per second (error 429) |
| **Exponential backoff** | On failure, wait longer each retry: 1s, 2s, 4s, 8s |
| **Dry-run** | A practice run that changes nothing |
| **Unit tests** | Small automatic checks of one function with fake input |
| **Environment variables** | Secrets/settings kept outside the code (`.env`, GitHub Secrets) |
