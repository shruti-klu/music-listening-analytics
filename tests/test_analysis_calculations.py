import json
from pathlib import Path

import pandas as pd
import pytest

from analysis_calculations import (
    clean_records,
    compare_external_genres,
    flag_monthly_outliers,
    genre_share,
    listening_time_trends,
    read_record_collection,
    read_external_reference,
    summarize_data,
    summarize_with_collections,
    top_artists,
    total_listening_hours,
)


@pytest.fixture
def sample_records():
    return [
        {"date": "2026-01-10", "track": "Track A", "artist": "Artist A", "genre": "Pop", "duration_seconds": 180, "play_count": 2},
        {"date": "2026-01-12", "track": "Track B", "artist": "Artist B", "genre": "Rock", "duration_seconds": 300, "play_count": 3},
        {"date": "2026-02-02", "track": "Track C", "artist": "Artist A", "genre": "Pop", "duration_seconds": 240, "play_count": 1},
    ]


@pytest.fixture
def clean_data(sample_records):
    return clean_records(sample_records)


@pytest.mark.parametrize(
    "limit, expected_artists",
    [(1, ["Artist A"]), (2, ["Artist A", "Artist B"]), (0, [])],
)
def test_top_artists_is_parameterized(clean_data, limit, expected_artists):
    assert top_artists(clean_data, limit)["artist"].tolist() == expected_artists


def test_genre_share_totals_100_percent(clean_data):
    result = genre_share(clean_data)
    assert round(result["genre_share_pct"].sum(), 2) == 100.00
    assert result.iloc[0]["genre"] == "Pop"
    assert result.iloc[0]["genre_share_pct"] == 50.00


def test_listening_hours_formula(clean_data):
    assert total_listening_hours(clean_data) == 0.42


def test_monthly_trends_group_plays_and_hours(clean_data):
    trends = listening_time_trends(clean_data)
    assert trends["month"].tolist() == ["2026-01", "2026-02"]
    assert trends["play_count"].tolist() == [5, 1]
    assert round(trends["listening_hours"].sum(), 2) == 0.42


def test_cleaning_converts_types_and_removes_invalid_and_duplicate_rows(sample_records):
    messy = sample_records + [sample_records[0], {**sample_records[0], "play_count": -2}, {**sample_records[0], "artist": " "}]
    cleaned = clean_records(messy)
    assert len(cleaned) == 3
    assert pd.api.types.is_integer_dtype(cleaned["play_count"])
    assert pd.api.types.is_datetime64_any_dtype(cleaned["date"])


def test_empty_input_returns_empty_tables():
    empty = clean_records([])
    results = summarize_data(empty)
    assert results["total_plays"] == 0
    assert results["total_listening_hours"] == 0.0
    assert top_artists(empty).empty
    assert genre_share(empty).empty
    assert listening_time_trends(empty).empty


def test_collection_summary_uses_valid_records(sample_records):
    result = summarize_with_collections(sample_records + [{"artist": "Bad row"}])
    assert result["top_artists"] == [("Artist A", 3), ("Artist B", 3)]
    assert result["genre_plays"] == {"Pop": 3, "Rock": 3}
    assert result["monthly_plays"] == {"2026-01": 5, "2026-02": 1}


def test_external_genre_join_reports_share_difference(clean_data):
    local = genre_share(clean_data)
    external = [
        {"genre": "Pop", "external_plays": 100},
        {"genre": "Rock", "external_plays": 300},
        {"genre": "Jazz", "external_plays": 0},
    ]
    result = compare_external_genres(local, external).set_index("genre")
    assert result.loc["Pop", "external_share_pct"] == 25.0
    assert result.loc["Pop", "share_difference_pp"] == 25.0
    assert result.loc["Jazz", "play_count"] == 0


def test_monthly_outliers_need_at_least_four_periods():
    short = pd.DataFrame({"month": ["2026-01", "2026-02", "2026-03"], "play_count": [1, 2, 100]})
    assert flag_monthly_outliers(short)["is_outlier"].tolist() == [False, False, False]
    long = pd.DataFrame({"month": ["1", "2", "3", "4", "5"], "play_count": [10, 11, 12, 13, 100]})
    assert bool(flag_monthly_outliers(long)["is_outlier"].tolist()[-1]) is True


def test_reads_json_record_list(tmp_path, sample_records):
    path = Path(tmp_path) / "records.json"
    path.write_text(json.dumps({"records": sample_records}), encoding="utf-8")
    assert len(read_record_collection(path)) == 3


def test_external_comparison_requires_expected_columns(clean_data):
    with pytest.raises(ValueError, match="genre and external_plays"):
        compare_external_genres(genre_share(clean_data), [{"genre": "Pop", "count": 4}])


def test_external_reference_csv_reader(tmp_path):
    path = Path(tmp_path) / "external.csv"
    path.write_text("genre,external_plays\nPop,12\n", encoding="utf-8")
    assert read_external_reference(path) == [{"genre": "Pop", "external_plays": "12"}]


@pytest.mark.parametrize(
    "duration, plays, expected_hours",
    [(180, 1, 0.05), (300, 6, 0.50), (900, 4, 1.00)],
)
def test_listening_hours_with_three_sample_cases(duration, plays, expected_hours):
    row = {"date": "2026-01-10", "track": "T", "artist": "A", "genre": "Pop", "duration_seconds": duration, "play_count": plays}
    assert total_listening_hours(clean_records([row])) == expected_hours


@pytest.mark.parametrize(
    "counts, expected",
    [([4], [100.0]), ([1, 1], [50.0, 50.0]), ([1, 3], [75.0, 25.0])],
)
def test_genre_share_with_three_sample_cases(counts, expected):
    records = [
        {"date": "2026-01-10", "track": f"T{i}", "artist": f"A{i}", "genre": f"G{i}", "duration_seconds": 180, "play_count": count}
        for i, count in enumerate(counts)
    ]
    assert genre_share(clean_records(records))["genre_share_pct"].tolist() == expected


def test_reads_listening_csv(tmp_path, sample_records):
    path = Path(tmp_path) / "records.csv"
    pd.DataFrame(sample_records).to_csv(path, index=False)
    assert len(read_record_collection(path)) == 3


def test_plot_analysis_writes_three_charts(clean_data, tmp_path):
    from analysis_calculations import plot_analysis
    paths = plot_analysis(clean_data, tmp_path)
    assert set(paths) == {"top_artists", "genre_share", "monthly_trends"}
    assert all(path.exists() for path in paths.values())


def test_empty_outlier_table_is_safe():
    empty = pd.DataFrame(columns=["month", "play_count"])
    result = flag_monthly_outliers(empty)
    assert result.empty
    assert "is_outlier" in result.columns


