import argparse
import logging

from airtable_api import send_to_airtable
from config import load_config
from notion_api import fetch_all_tasks
from transform import transform_tasks

log = logging.getLogger("sync")


def main():
    parser = argparse.ArgumentParser(description="Sync Notion tasks to Airtable.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Read and transform the tasks, but don't write to Airtable.",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-7s  %(message)s",
    )

    config = load_config()

    # 1. EXTRACT
    tasks = fetch_all_tasks(config["NOTION_TOKEN"], config["NOTION_DATABASE_ID"])
    # 2. TRANSFORM
    records = transform_tasks(tasks)
    log.info("Fetched %d tasks from Notion", len(records))

    if args.dry_run:
        for row in records:
            log.info("Would send: %s", row)
        log.info("Dry run: nothing was written to Airtable.")
        return

    # 3. LOAD
    created, updated = send_to_airtable(
        records,
        config["AIRTABLE_TOKEN"],
        config["AIRTABLE_BASE_ID"],
        config["AIRTABLE_TABLE_NAME"],
    )
    log.info("Done! %d created, %d updated.", created, updated)


if __name__ == "__main__":
    main()