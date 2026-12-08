from transform import plain_text, read_property, task_to_fields, transform_tasks


def make_page(archived=False):
    """A fake Notion page that looks like what the API returns."""
    return {
        "id": "page-123",
        "url": "https://www.notion.so/page-123",
        "archived": archived,
        "properties": {
            "Name": {"type": "title", "title": [{"plain_text": "Fix "}, {"plain_text": "login bug"}]},
            "Status": {"type": "status", "status": {"name": "In progress"}},
            "Priority": {"type": "select", "select": {"name": "High"}},
            "Due Date": {"type": "date", "date": {"start": "2026-12-15"}},
            "Notes": {"type": "rich_text", "rich_text": []},
        },
    }


def test_plain_text_joins_pieces():
    assert plain_text([{"plain_text": "Hello "}, {"plain_text": "world"}]) == "Hello world"


def test_empty_select_returns_none():
    assert read_property({"type": "select", "select": None}) is None


def test_task_to_fields_maps_every_column():
    assert task_to_fields(make_page()) == {
        "Notion ID": "page-123",
        "Task Name": "Fix login bug",
        "Status": "In progress",
        "Priority": "High",
        "Due Date": "2026-12-15",
        "Notes": None,
        "Notion URL": "https://www.notion.so/page-123",
    }


def test_archived_tasks_are_skipped():
    rows = transform_tasks([make_page(), make_page(archived=True)])
    assert len(rows) == 1


def test_missing_column_does_not_crash():
    page = make_page()
    del page["properties"]["Priority"]
    assert task_to_fields(page)["Priority"] is None