import logging
import time

import requests

log = logging.getLogger(__name__)

RETRY_CODES = {429, 500, 502, 503, 504}   # "too many requests" + temporary server errors


def request_with_retry(method, url, max_retries=4, **kwargs):
    """Send a request. If the API is busy or temporarily down, wait and try again."""
    for attempt in range(max_retries + 1):
        try:
            response = requests.request(method, url, timeout=30, **kwargs)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == max_retries:
                raise
            wait = 2 ** attempt
            log.warning("Network problem, retrying in %ss...", wait)
            time.sleep(wait)
            continue

        if response.status_code in RETRY_CODES and attempt < max_retries:
            try:
                wait = float(response.headers.get("Retry-After", 2 ** attempt))
            except ValueError:
                wait = 2 ** attempt
            log.warning("Got %s, retrying in %ss...", response.status_code, wait)
            time.sleep(wait)
            continue

        if not response.ok:
            log.error("%s %s -> %s %s", method, url, response.status_code, response.text)
            response.raise_for_status()
        return response