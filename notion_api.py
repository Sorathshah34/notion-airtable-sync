from http_utils import request_with_retry

NOTION_VERSION = "2022-06-28"


def fetch_all_tasks(token, database_id):
    """Read every page from the Notion database, 100 at a time."""
    url = f"https://api.notion.com/v1/databases/{database_id}/query"
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }

    all_tasks = []
    cursor = None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        data = request_with_retry("POST", url, headers=headers, json=body).json()
        all_tasks.extend(data["results"])
        if not data["has_more"]:
            return all_tasks
        cursor = data["next_cursor"]