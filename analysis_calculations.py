"""Reusable calculations for a small music listening history dataset."""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Iterable, Mapping, TypedDict


class ListeningRecord(TypedDict):
    date: str
    track: str
    artist: str
    genre: str
    duration_seconds: int
    play_count: int


def clean_records(rows: Iterable[Mapping[str, object]]) -> list[ListeningRecord]:
    """Convert rows to typed records and skip incomplete, invalid, or duplicate rows."""
    required = {"date", "track", "artist", "genre", "duration_seconds", "play_count"}
    cleaned: list[ListeningRecord] = []
    seen: set[tuple[str, str, str]] = set()
    for row in rows:
        if not required.issubset(row.keys()):
            continue
        try:
            record: ListeningRecord = {
                "date": str(row["date"]).strip(),
                "track": str(row["track"]).strip(),
                "artist": str(row["artist"]).strip(),
                "genre": str(row["genre"]).strip(),
                "duration_seconds": int(row["duration_seconds"]),
                "play_count": int(row["play_count"]),
            }
            date.fromisoformat(record["date"])
        except (TypeError, ValueError):
            continue
        if not all(record[k] for k in ("track", "artist", "genre")):
            continue
        if record["duration_seconds"] <= 0 or record["play_count"] <= 0:
            continue
        key = (record["date"], record["track"], record["artist"])
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(record)
    return cleaned


def read_listening_csv(path: str | Path) -> list[ListeningRecord]:
    """Read a CSV file and return cleaned listening records."""
    with Path(path).open("r", newline="", encoding="utf-8-sig") as file:
        return clean_records(csv.DictReader(file))


def top_artists(records: Iterable[ListeningRecord], limit: int = 5) -> list[tuple[str, int]]:
    """Return artists ordered by play count, highest first."""
    if limit < 0:
        raise ValueError("limit must be zero or greater")
    totals = Counter({})
    for record in records:
        totals[record["artist"]] += record["play_count"]
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:limit]


def genre_share(records: Iterable[ListeningRecord]) -> list[tuple[str, int, float]]:
    """Return (genre, plays, percentage) rows, sorted by plays descending."""
    totals = Counter()
    for record in records:
        totals[record["genre"]] += record["play_count"]
    overall = sum(totals.values())
    if overall == 0:
        return []
    return [(genre, count, round(count / overall * 100, 2))
            for genre, count in sorted(totals.items(), key=lambda item: (-item[1], item[0]))]


def total_listening_hours(records: Iterable[ListeningRecord]) -> float:
    """Estimate listening hours as duration_seconds times play_count / 3600."""
    total_seconds = sum(r["duration_seconds"] * r["play_count"] for r in records)
    return round(total_seconds / 3600, 2)


def listening_time_trends(records: Iterable[ListeningRecord]) -> list[tuple[str, int, float]]:
    """Return month, plays, and listening hours, in calendar order."""
    monthly: defaultdict[str, list[int]] = defaultdict(lambda: [0, 0])
    for record in records:
        month = record["date"][:7]
        monthly[month][0] += record["play_count"]
        monthly[month][1] += record["duration_seconds"] * record["play_count"]
    return [(month, values[0], round(values[1] / 3600, 2))
            for month, values in sorted(monthly.items())]


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize music listening records")
    parser.add_argument("csv_file", nargs="?", default="data/listening_history.csv")
    args = parser.parse_args()
    records = read_listening_csv(args.csv_file)
    total_plays = sum(row["play_count"] for row in records)
    print(f"Accepted records: {len(records)}")
    print(f"Total plays: {total_plays}")
    print(f"Estimated listening hours: {total_listening_hours(records):.2f}")
    print("Top artists:")
    for artist, plays in top_artists(records):
        print(f"  {artist}: {plays}")
    print("Genre share:")
    for genre, plays, share in genre_share(records):
        print(f"  {genre}: {plays} plays ({share:.2f}%)")
    print("Monthly trends (month, plays, hours):")
    for month, plays, hours in listening_time_trends(records):
        print(f"  {month}: {plays}, {hours:.2f}")


if __name__ == "__main__":
    main()
