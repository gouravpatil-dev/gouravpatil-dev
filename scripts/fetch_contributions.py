"""Fetch the public contribution calendar (no token needed) -> data/contributions.json"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup

USERNAME = "gouravpatil-dev"
URL = f"https://github.com/users/{USERNAME}/contributions"
OUT = Path(__file__).resolve().parent.parent / "data" / "contributions.json"


def fetch_days():
    resp = requests.get(URL, headers={"User-Agent": "profile-readme-bot"}, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # tooltip text ("3 contributions on ..." / "No contributions on ...") keyed by cell id
    counts = {}
    for tip in soup.find_all("tool-tip"):
        text = tip.get_text(strip=True)
        m = re.match(r"(\d+) contribution", text)
        counts[tip.get("for")] = int(m.group(1)) if m else 0

    days = []
    for td in soup.select("td.ContributionCalendar-day"):
        cell_id = td.get("id", "")
        m = re.match(r"contribution-day-component-(\d+)-(\d+)", cell_id)
        if not m or not td.get("data-date"):
            continue
        days.append(
            {
                "date": td["data-date"],
                "row": int(m.group(1)),  # 0 = Sunday
                "col": int(m.group(2)),  # week column
                "level": int(td.get("data-level", 0)),
                "count": counts.get(cell_id, 0),
            }
        )
    days.sort(key=lambda d: d["date"])
    return days


def streaks(days):
    by_date = {d["date"]: d["count"] for d in days}
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    # current streak: today may still be empty, so start from yesterday in that case
    cur = date.fromisoformat(days[-1]["date"])
    if by_date.get(cur.isoformat(), 0) == 0:
        cur -= timedelta(days=1)
    current = 0
    while by_date.get(cur.isoformat(), 0) > 0:
        current += 1
        cur -= timedelta(days=1)
    return current, longest


def main():
    days = fetch_days()
    if not days:
        sys.exit("No contribution cells found - GitHub's markup may have changed.")
    current, longest = streaks(days)
    data = {
        "username": USERNAME,
        "total": sum(d["count"] for d in days),
        "current_streak": current,
        "longest_streak": longest,
        "days": days,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f"{len(days)} days, {data['total']} contributions, streak {current}/{longest}")


if __name__ == "__main__":
    main()
