import unittest
from analysis_calculations import clean_records, genre_share, listening_time_trends, top_artists, total_listening_hours


def rec(day, artist, genre, duration, plays, track="Song"):
    return {"date": day, "track": track, "artist": artist, "genre": genre,
            "duration_seconds": duration, "play_count": plays}


class CalculationTests(unittest.TestCase):
    def test_top_artists_three_sample_cases(self):
        cases = [
            ([rec("2026-01-01", "A", "Pop", 60, 3), rec("2026-01-02", "B", "Jazz", 60, 5)], [("B", 5), ("A", 3)]),
            ([rec("2026-01-01", "A", "Pop", 60, 2), rec("2026-01-02", "A", "Pop", 60, 4)], [("A", 6)]),
            ([rec("2026-01-01", "B", "Pop", 60, 1), rec("2026-01-02", "A", "Pop", 60, 1)], [("A", 1), ("B", 1)]),
        ]
        for records, expected in cases:
            with self.subTest(expected=expected): self.assertEqual(top_artists(records), expected)

    def test_genre_share_three_sample_cases(self):
        cases = [
            ([rec("2026-01-01", "A", "Pop", 60, 3), rec("2026-01-02", "B", "Jazz", 60, 1)], [("Pop", 3, 75.0), ("Jazz", 1, 25.0)]),
            ([rec("2026-01-01", "A", "Pop", 60, 2)], [("Pop", 2, 100.0)]),
            ([rec("2026-01-01", "A", "Jazz", 60, 1), rec("2026-01-02", "B", "Pop", 60, 1)], [("Jazz", 1, 50.0), ("Pop", 1, 50.0)]),
        ]
        for records, expected in cases:
            with self.subTest(expected=expected): self.assertEqual(genre_share(records), expected)

    def test_listening_hours_three_sample_cases(self):
        cases = [([rec("2026-01-01", "A", "Pop", 3600, 1)], 1.0),
                 ([rec("2026-01-01", "A", "Pop", 1800, 2)], 1.0),
                 ([rec("2026-01-01", "A", "Pop", 900, 4)], 1.0)]
        for records, expected in cases:
            with self.subTest(expected=expected): self.assertEqual(total_listening_hours(records), expected)

    def test_monthly_trends_three_sample_cases(self):
        cases = [
            ([rec("2026-01-02", "A", "Pop", 3600, 2)], [("2026-01", 2, 2.0)]),
            ([rec("2026-01-02", "A", "Pop", 1800, 2), rec("2026-02-02", "B", "Jazz", 3600, 1)], [("2026-01", 2, 1.0), ("2026-02", 1, 1.0)]),
            ([rec("2026-03-02", "A", "Pop", 3600, 1), rec("2026-03-12", "B", "Jazz", 1800, 2)], [("2026-03", 3, 2.0)]),
        ]
        for records, expected in cases:
            with self.subTest(expected=expected): self.assertEqual(listening_time_trends(records), expected)

    def test_clean_records_skips_duplicate_invalid_and_missing_rows(self):
        valid = rec("2026-01-01", "A", "Pop", 200, 1)
        rows = [valid, valid, rec("bad-date", "B", "Pop", 200, 1), rec("2026-01-02", "C", "Pop", 0, 1)]
        self.assertEqual(clean_records(rows), [valid])


if __name__ == "__main__": unittest.main()
