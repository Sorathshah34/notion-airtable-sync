def plain_text(rich_text):
    """Notion splits text into styled pieces. Join them into one string."""
    return "".join(part["plain_text"] for part in rich_text)


def read_property(prop):
    """Get the simple value out of one Notion property."""
    if not prop:                 # column missing in Notion
        return None
    kind = prop["type"]
    value = prop[kind]

    if kind in ("title", "rich_text"):
        return plain_text(value) or None
    if kind in ("select", "status"):
        return value["name"] if value else None
    if kind == "date":
        return value["start"] if value else None
    return None


def task_to_fields(page):
    """Turn one Notion page into one Airtable row."""
    props = page["properties"]
    return {
        "Notion ID": page["id"],
        "Task Name": read_property(props.get("Name")),
        "Status": read_property(props.get("Status")),
        "Priority": read_property(props.get("Priority")),
        "Due Date": read_property(props.get("Due Date")),
        "Notes": read_property(props.get("Notes")),
        "Notion URL": page["url"],
    }


def transform_tasks(tasks):
    """Transform all tasks, skipping archived (deleted) ones."""
    return [task_to_fields(task) for task in tasks if not task.get("archived")]