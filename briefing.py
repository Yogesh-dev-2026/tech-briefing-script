#!/usr/bin/env python3
"""Print the five top stories from Hacker News."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.error import URLError
from urllib.request import urlopen

API_BASE = "https://hacker-news.firebaseio.com/v0"
TIMEOUT_SECONDS = 3
CACHE_TTL_SECONDS = 60
MAX_STORY_WORKERS = 5

_story_cache = {}
_story_cache_lock = Lock()


def fetch_json(url):
    with urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def fetch_top_stories(limit=5):
    now = monotonic()
    with _story_cache_lock:
        cached = _story_cache.get(limit)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return list(cached[1])

    try:
        story_ids = fetch_json(f"{API_BASE}/topstories.json")[:limit]
        worker_count = max(1, min(MAX_STORY_WORKERS, len(story_ids)))
        with ThreadPoolExecutor(max_workers=worker_count) as executor:
            stories = list(
                executor.map(
                    lambda story_id: fetch_json(f"{API_BASE}/item/{story_id}.json"),
                    story_ids,
                )
            )
        stories = [story for story in stories if story]
    except (URLError, TimeoutError, json.JSONDecodeError):
        with _story_cache_lock:
            cached = _story_cache.get(limit)
            if cached:
                return list(cached[1])
        raise

    with _story_cache_lock:
        _story_cache[limit] = (monotonic(), stories)
    return list(stories)


def main():
    try:
        stories = fetch_top_stories()
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        print(f"Could not fetch Hacker News stories: {error}", file=sys.stderr)
        return 1

    lines = [f"# Top 5 Hacker News Stories — {date.today().isoformat()}", ""]
    for number, story in enumerate(stories, start=1):
        if not story:
            continue
        story_id = story["id"]
        title = story.get("title", "Untitled")
        link = story.get("url") or f"https://news.ycombinator.com/item?id={story_id}"
        lines.append(f"{number}. [{title}]({link})")

    summary = "\n".join(lines) + "\n"
    try:
        Path("today_news.md").write_text(summary, encoding="utf-8")
    except OSError as error:
        print(f"Could not save today_news.md: {error}", file=sys.stderr)
        return 1

    print(summary, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
