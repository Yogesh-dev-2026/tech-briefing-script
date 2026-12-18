#!/usr/bin/env python3
"""Print the five top stories from Hacker News."""

import json
import sys
from datetime import date
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

API_BASE = "https://hacker-news.firebaseio.com/v0"
TIMEOUT_SECONDS = 10


def fetch_json(url):
    with urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def fetch_top_stories(limit=5):
    story_ids = fetch_json(f"{API_BASE}/topstories.json")[:limit]
    return [
        story
        for story in (
            fetch_json(f"{API_BASE}/item/{story_id}.json")
            for story_id in story_ids
        )
        if story
    ]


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
