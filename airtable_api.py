import time
from urllib.parse import quote

from http_utils import request_with_retry

BATCH_SIZE = 10   # Airtable's limit per request


def send_to_airtable(records, token, base_id, table_name):
    """Upsert rows into Airtable, matching on 'Notion ID'. Returns (created, updated)."""
    url = f"https://api.airtable.com/v0/{base_id}/{quote(table_name)}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    created = 0
    updated = 0
    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]
        body = {
            "performUpsert": {"fieldsToMergeOn": ["Notion ID"]},
            "records": [{"fields": row} for row in batch],
            "typecast": True,
        }
        data = request_with_retry("PATCH", url, headers=headers, json=body).json()
        created += len(data.get("createdRecords", []))
        updated += len(data.get("updatedRecords", []))
        time.sleep(0.25)   # stay under 5 requests/second

    return created, updated