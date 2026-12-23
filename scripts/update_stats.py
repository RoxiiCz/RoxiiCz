#!/usr/bin/env python3
"""Generate a self-contained SVG from public GitHub REST API data."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import Request, urlopen

API = "https://api.github.com"
ROOT = Path(__file__).resolve().parents[1]
COLORS = ("#62e6d2", "#59a5ff", "#a4a0fa", "#b3ddef", "#71869d")


def fetch_json(path, token=None):
    if not path.startswith("/"):
        raise ValueError("Expected an API-relative path")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "RoxiiCz-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(API + path, headers=headers), timeout=30) as response:
        return json.load(response)


def load_public_data(username, token=None):
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", username):
        raise ValueError("Invalid GitHub username")
    encoded = quote(username, safe="")
    user = fetch_json(f"/users/{encoded}", token)
    repos = []
    page = 1
    while True:
        batch = fetch_json(
            f"/users/{encoded}/repos?type=owner&per_page=100&page={page}", token
        )
        if not isinstance(batch, list):
            raise ValueError("Unexpected GitHub repositories response")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return user, repos


def summarize(username, user, repos):
    # Explicitly require private=false, including when authenticated.
    public = [
        r for r in repos
        if r.get("private") is False
        and r.get("owner", {}).get("login", "").casefold() == username.casefold()
        and r.get("name", "").casefold() != username.casefold()
    ]
    originals = [r for r in public if r.get("fork") is False]
    languages = Counter(r["language"] for r in originals if r.get("language"))
    return {
        "repos": len(public),
        "stars": sum(r.get("stargazers_count", 0) for r in originals),
        "followers": int(user.get("followers", 0)),
        "languages": sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:5],
    }


def render(stats=None, updated=None):
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="285" viewBox="0 0 1200 285" role="img" aria-label="Public GitHub profile metrics">
<rect x="1" y="1" width="1198" height="283" rx="18" fill="#0d1724" stroke="#33465b" stroke-width="2"/>
<g font-family="Segoe UI,Arial,sans-serif">
<text x="38" y="39" font-size="20" font-weight="600" fill="#dbe9f5">PUBLIC GITHUB METRICS</text>''']
    values = stats or {"repos": "—", "stars": "—", "followers": "—", "languages": []}
    for x, label, key in [(38, "PUBLIC REPOSITORIES", "repos"), (414, "STARS · NON-FORK REPOS", "stars"), (790, "FOLLOWERS", "followers")]:
        parts.append(f'<rect x="{x}" y="59" width="352" height="94" rx="12" fill="#142436" stroke="#30465b"/>')
        value = values[key]
        display = f"{value:,}" if isinstance(value, int) else escape(value)
        parts.append(f'<text x="{x+20}" y="102" font-size="36" font-weight="700" fill="#65e7d4">{display}</text>')
        parts.append(f'<text x="{x+20}" y="134" font-size="15" font-weight="600" letter-spacing=".8" fill="#a8bed0">{label}</text>')
    parts.append('<text x="38" y="184" font-size="16" fill="#dbe9f5">Primary languages by public non-fork repository count</text>')
    langs = values["languages"]
    if langs:
        total = sum(v for _, v in langs)
        x = 38.0
        for i, (name, count) in enumerate(langs):
            w = 1104.0 * count / total
            parts.append(f'<rect x="{x:.2f}" y="196" width="{w:.2f}" height="12" fill="{COLORS[i]}"/>')
            x += w
        for i, (name, count) in enumerate(langs):
            x = 38 + i * 220
            label = str(name)
            if len(label) > 20:
                label = label[:19] + "…"
            parts.append(f'<circle cx="{x+5}" cy="229" r="5" fill="{COLORS[i]}"/>')
            parts.append(f'<text x="{x+17}" y="234" font-size="14" fill="#c6d9eb">{escape(label)} · {count}</text>')
    else:
        status = "No primary language data" if stats else "Available after the first workflow run"
        parts.append(f'<text x="38" y="224" font-size="16" fill="#94a9bf">{status}</text>')
    note = f"Updated {updated} UTC · Top 5 languages · Profile repository excluded" if updated else "First update: enable and run the GitHub Actions workflow."
    parts.append(f'<text x="38" y="263" font-size="13" fill="#94a9bf">{escape(note)}</text></g></svg>')
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default="RoxiiCz")
    parser.add_argument("--output", type=Path, default=ROOT / "assets" / "github-stats.svg")
    parser.add_argument("--placeholder", action="store_true", help="Render an initial card without network access")
    args = parser.parse_args()
    if args.placeholder:
        svg = render()
    else:
        user, repos = load_public_data(args.username, os.getenv("GITHUB_TOKEN"))
        svg = render(summarize(args.username, user, repos), datetime.now(timezone.utc).date().isoformat())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
