"""Flask application for the Hacker News briefing."""

import json
from urllib.error import URLError

from flask import Flask, jsonify, render_template

from briefing import fetch_top_stories

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/stories")
def stories():
    try:
        return jsonify(fetch_top_stories())
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        app.logger.error("Could not fetch Hacker News stories: %s", error)
        return jsonify({"error": "Could not fetch Hacker News stories"}), 502


if __name__ == "__main__":
    app.run()
