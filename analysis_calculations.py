"""Reusable music-listening calculations for the data-analysis assignment.

The module accepts local CSV/JSON listening records, cleans them with Pandas,
uses NumPy for calculations, and can compare local genre shares with a separate
reference CSV. Reference comparisons are descriptive, not causal.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, TypedDict

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = (
    "date", "track", "artist", "genre", "duration_seconds", "play_count"
)
TEXT_COLUMNS = ("track", "artist", "genre")


class ListeningRecord(TypedDict):
    date: str
    track: str
    artist: str
    genre: str
    duration_seconds: int
    play_count: int


def read_record_collection(path: str | Path) -> list[dict[str, Any]]:
    """Read local CSV or JSON rows into a standard Python list of dictionaries."""
    source = Path(path)
    if source.suffix.lower() == ".csv":
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or not set(REQUIRED_COLUMNS).issubset(reader.fieldnames):
                raise ValueError(f"CSV must contain: {', '.join(REQUIRED_COLUMNS)}")
            return list(reader)
    if source.suffix.lower() == ".json":
        with source.open("r", encoding="utf-8-sig") as stream:
            payload = json.load(stream)
        rows = payload.get("records") if isinstance(payload, dict) else payload
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError("JSON must be a list of rows or an object with a 'records' list")
        return rows
    raise ValueError("Use a .csv or .json input file")


def clean_records(records: Iterable[dict[str, Any]]) -> pd.DataFrame:
    """Normalize columns and types, then remove incomplete, invalid, or duplicate rows."""
    frame = pd.DataFrame(list(records))
    if frame.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)
    missing_columns = set(REQUIRED_COLUMNS) - set(frame.columns)
    if missing_columns:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing_columns))}")
    frame = frame.loc[:, list(REQUIRED_COLUMNS)].copy()

    for column in TEXT_COLUMNS:
        frame[column] = frame[column].astype("string").map(lambda value: value.strip() if pd.notna(value) else value)
        frame[column] = frame[column].replace("", pd.NA)

    original_dates = frame["date"].astype("string").str.strip()
    parsed_dates = pd.to_datetime(original_dates, format="%Y-%m-%d", errors="coerce")
    date_is_strict = parsed_dates.dt.strftime("%Y-%m-%d").astype("string").eq(original_dates)
    frame["date"] = parsed_dates.where(date_is_strict)

    for column in ("duration_seconds", "play_count"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    valid = frame.loc[:, list(REQUIRED_COLUMNS)].notna().all(axis=1)
    valid &= frame["duration_seconds"].between(1, 1800)
    valid &= frame["play_count"].ge(1)
    valid &= np.isclose(frame["duration_seconds"] % 1, 0)
    valid &= np.isclose(frame["play_count"] % 1, 0)
    frame = frame.loc[valid, REQUIRED_COLUMNS].copy()
    frame = frame.drop_duplicates(subset=list(REQUIRED_COLUMNS), keep="first")
    if frame.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    frame["duration_seconds"] = frame["duration_seconds"].astype("int64")
    frame["play_count"] = frame["play_count"].astype("int64")
    frame["date"] = pd.to_datetime(frame["date"]).dt.normalize()
    return frame.reset_index(drop=True)


def summarize_with_collections(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Count artist, genre, and month totals using Counter and defaultdict."""
    artist_plays: Counter[str] = Counter()
    genre_plays: defaultdict[str, int] = defaultdict(int)
    month_plays: defaultdict[str, int] = defaultdict(int)
    for row in records:
        try:
            plays = int(row["play_count"])
            if plays < 1:
                continue
            artist_plays[str(row["artist"]).strip()] += plays
            genre_plays[str(row["genre"]).strip()] += plays
            month_plays[str(row["date"])[:7]] += plays
        except (KeyError, TypeError, ValueError):
            continue
    return {
        "top_artists": artist_plays.most_common(),
        "genre_plays": dict(genre_plays),
        "monthly_plays": dict(sorted(month_plays.items())),
    }


def top_artists(data: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    """Return the top artists by total plays. Ties sort alphabetically."""
    columns = ["artist", "play_count"]
    if data.empty or limit <= 0:
        return pd.DataFrame(columns=columns)
    result = (data.groupby("artist", as_index=False)["play_count"].sum()
              .sort_values(["play_count", "artist"], ascending=[False, True], kind="stable"))
    return result.head(limit).reset_index(drop=True)


def genre_share(data: pd.DataFrame) -> pd.DataFrame:
    """Return total plays and each genre's percentage of all valid plays."""
    columns = ["genre", "play_count", "genre_share_pct"]
    if data.empty:
        return pd.DataFrame(columns=columns)
    result = data.groupby("genre", as_index=False)["play_count"].sum()
    total = int(result["play_count"].sum())
    if total == 0:
        result["genre_share_pct"] = 0.0
    else:
        result["genre_share_pct"] = np.round(
            np.divide(result["play_count"].to_numpy(dtype=float), total) * 100, 2
        )
    return result.sort_values(["play_count", "genre"], ascending=[False, True]).reset_index(drop=True)


def total_listening_hours(data: pd.DataFrame) -> float:
    """Estimate total listening hours as duration times play count."""
    if data.empty:
        return 0.0
    seconds = np.multiply(
        data["duration_seconds"].to_numpy(dtype=float),
        data["play_count"].to_numpy(dtype=float),
    ).sum()
    return round(float(seconds / 3600), 2)


def listening_time_trends(data: pd.DataFrame) -> pd.DataFrame:
    """Return monthly play and estimated listening-hour trends."""
    columns = ["month", "play_count", "listening_hours"]
    if data.empty:
        return pd.DataFrame(columns=columns)
    work = data.copy()
    work["month"] = work["date"].dt.strftime("%Y-%m")
    work["listening_hours"] = (
        work["duration_seconds"] * work["play_count"] / 3600
    )
    return (work.groupby("month", as_index=False)
            .agg(play_count=("play_count", "sum"), listening_hours=("listening_hours", "sum"))
            .sort_values("month").reset_index(drop=True))


def flag_monthly_outliers(trends: pd.DataFrame) -> pd.DataFrame:
    """Flag play-count outliers with the 1.5 x IQR rule; fewer than 4 months are inconclusive."""
    result = trends.copy()
    if result.empty:
        result["is_outlier"] = pd.Series(dtype=bool)
        return result
    values = result["play_count"].to_numpy(dtype=float)
    if len(values) < 4:
        result["is_outlier"] = False
        return result
    q1, q3 = np.quantile(values, [0.25, 0.75])
    spread = q3 - q1
    low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
    result["is_outlier"] = (values < low) | (values > high)
    return result


def read_external_reference(path: str | Path) -> list[dict[str, Any]]:
    """Read a separate CSV/JSON extract with genre and external_plays columns."""
    source = Path(path)
    if source.suffix.lower() == ".csv":
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or not {"genre", "external_plays"}.issubset(reader.fieldnames):
                raise ValueError("External CSV must contain genre and external_plays")
            return list(reader)
    if source.suffix.lower() == ".json":
        with source.open("r", encoding="utf-8-sig") as stream:
            payload = json.load(stream)
        rows = payload.get("records") if isinstance(payload, dict) else payload
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError("External JSON must be a list or contain a records list")
        if any(not {"genre", "external_plays"}.issubset(row) for row in rows):
            raise ValueError("External JSON rows must contain genre and external_plays")
        return rows
    raise ValueError("Use a .csv or .json external reference file")

def compare_external_genres(
    local_genres: pd.DataFrame,
    external_records: Iterable[dict[str, Any]],
) -> pd.DataFrame:
    """Join local genre shares to an external CSV/API extract and compare shares.

    external_records must contain genre and external_plays. The comparison is
    descriptive: a share difference does not show that one dataset caused another.
    """
    external = pd.DataFrame(list(external_records))
    expected = {"genre", "external_plays"}
    if not expected.issubset(external.columns):
        raise ValueError("External rows must contain genre and external_plays")
    external["genre"] = external["genre"].astype("string").str.strip()
    external["external_plays"] = pd.to_numeric(external["external_plays"], errors="coerce")
    external = external.dropna(subset=["genre", "external_plays"])
    external = external.loc[external["external_plays"].ge(0)]
    external = external.groupby("genre", as_index=False)["external_plays"].sum()
    external_total = float(external["external_plays"].sum())
    external["external_share_pct"] = (
        np.round(external["external_plays"] / external_total * 100, 2)
        if external_total else 0.0
    )

    local = local_genres.loc[:, ["genre", "play_count", "genre_share_pct"]].copy()
    joined = local.merge(external, on="genre", how="outer", validate="one_to_one")
    for column in ("play_count", "genre_share_pct", "external_plays", "external_share_pct"):
        joined[column] = joined[column].fillna(0)
    joined["share_difference_pp"] = np.round(
        joined["genre_share_pct"] - joined["external_share_pct"], 2
    )
    return joined.sort_values("share_difference_pp", ascending=False).reset_index(drop=True)


def summarize_data(data: pd.DataFrame) -> dict[str, Any]:
    """Run five analyses and return tables reused by the charting function."""
    trends = listening_time_trends(data)
    return {
        "record_count": len(data),
        "total_plays": int(data["play_count"].sum()) if not data.empty else 0,
        "total_listening_hours": total_listening_hours(data),
        "top_artists": top_artists(data),
        "genre_share": genre_share(data),
        "monthly_trends": trends,
        "monthly_outliers": flag_monthly_outliers(trends),
    }


def plot_analysis(data: pd.DataFrame, output_dir: str | Path = "analysis_charts") -> dict[str, Path]:
    """Save Seaborn charts directly from the same summary tables returned by summarize_data."""
    import matplotlib
    matplotlib.use('Agg', force=True)
    import matplotlib.pyplot as plt
    import seaborn as sns

    summary = summarize_data(data)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    charts = [
        ("top_artists", summary["top_artists"], "artist", "play_count", "Top artists by plays", "bar"),
        ("genre_share", summary["genre_share"], "genre", "genre_share_pct", "Genre share (%)", "bar"),
        ("monthly_trends", summary["monthly_trends"], "month", "play_count", "Monthly plays", "line"),
    ]
    for name, table, x_col, y_col, title, kind in charts:
        fig, ax = plt.subplots(figsize=(9, 5))
        if table.empty:
            ax.text(0.5, 0.5, "No valid data", ha="center", va="center")
        elif kind == "line":
            sns.lineplot(data=table, x=x_col, y=y_col, marker="o", estimator=None, ax=ax)
        else:
            sns.barplot(data=table, x=x_col, y=y_col, color="#0F766E", errorbar=None, ax=ax)
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        target = destination / f"{name}.png"
        fig.savefig(target, dpi=160)
        plt.close(fig)
        outputs[name] = target
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize a music listening CSV/JSON file")
    parser.add_argument("input", nargs="?", default="data/listening_history.csv")
    parser.add_argument("--reference", help="Optional CSV with genre,external_plays columns")
    parser.add_argument("--charts", default="analysis_charts", help="Folder for Seaborn PNG charts")
    args = parser.parse_args()

    records = read_record_collection(args.input)
    data = clean_records(records)
    summary = summarize_data(data)
    print(f"Accepted records: {summary['record_count']}")
    print(f"Total plays: {summary['total_plays']}")
    print(f"Estimated listening hours: {summary['total_listening_hours']}")
    print("\nTop artists:\n", summary["top_artists"].to_string(index=False))
    print("\nGenre share:\n", summary["genre_share"].to_string(index=False))
    print("\nMonthly trends and outliers:\n", summary["monthly_outliers"].to_string(index=False))
    if args.reference:
        reference_rows = read_external_reference(args.reference)
        # Reference files use genre/external_plays rather than listening-record columns.
        comparison = compare_external_genres(summary["genre_share"], reference_rows)
        print("\nLocal vs external genre-share comparison (percentage-point difference):\n",
              comparison.to_string(index=False))
    saved = plot_analysis(data, args.charts)
    print("\nCharts saved:")
    for name, path in saved.items():
        print(f"  {name}: {path}")


if __name__ == "__main__":
    main()




