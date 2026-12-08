import os

from dotenv import load_dotenv

REQUIRED = [
    "NOTION_TOKEN",
    "NOTION_DATABASE_ID",
    "AIRTABLE_TOKEN",
    "AIRTABLE_BASE_ID",
    "AIRTABLE_TABLE_NAME",
]


def load_config():
    """Read .env and stop with a clear message if something is missing."""
    load_dotenv()
    missing = [name for name in REQUIRED if not os.getenv(name)]
    if missing:
        raise SystemExit(f"Missing in .env: {', '.join(missing)}")
    return {name: os.getenv(name) for name in REQUIRED}