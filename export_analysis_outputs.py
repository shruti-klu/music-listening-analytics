"""Regenerate analysis CSV/JSON tables and Seaborn PNG charts from sample data."""
import json
from pathlib import Path

from analysis_calculations import (
    clean_records,
    compare_external_genres,
    plot_analysis,
    read_external_reference,
    read_record_collection,
    summarize_data,
)

ROOT = Path(__file__).resolve().parent
DATA = clean_records(read_record_collection(ROOT / "data" / "listening_history.csv"))
SUMMARY = summarize_data(DATA)
REFERENCE = read_external_reference(ROOT / "data" / "external_genre_reference_example.csv")
COMPARISON = compare_external_genres(SUMMARY["genre_share"], REFERENCE)
OUT = ROOT / "analysis_output"
OUT.mkdir(exist_ok=True)
for name in ("top_artists", "genre_share", "monthly_trends", "monthly_outliers"):
    SUMMARY[name].to_csv(OUT / f"{name}.csv", index=False)
COMPARISON.to_csv(OUT / "external_genre_comparison.csv", index=False)
(OUT / "summary.json").write_text(
    json.dumps({key: SUMMARY[key] for key in ("record_count", "total_plays", "total_listening_hours")}, indent=2),
    encoding="utf-8",
)
(OUT / "DATA_NOTE.txt").write_text(
    "Both included input files contain synthetic practice data. Replace the external reference with a teacher-approved source before making real-world comparisons.\n",
    encoding="utf-8",
)
charts = plot_analysis(DATA, ROOT / "analysis_charts")
print(f"Accepted records: {SUMMARY['record_count']}")
print(f"Total plays: {SUMMARY['total_plays']}")
print(f"Estimated listening hours: {SUMMARY['total_listening_hours']}")
print(f"Output tables: {OUT}")
print(f"Charts: {len(charts)} files in {ROOT / 'analysis_charts'}")
