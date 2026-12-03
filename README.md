# Music Listening Analytics: Data Analysis and Calculations

This Python project analyzes a sample listening-history dataset. It calculates top artists, genre shares, total listening hours, and monthly listening trends. It also compares genre shares with a clearly labeled synthetic reference dataset and includes automated tests.

## Project files

- `analysis_calculations.py`: data cleaning, reusable calculations, external comparison, and chart functions.
- `export_analysis_outputs.py`: creates report tables and charts from the sample CSV.
- `data/`: sample listening history and synthetic genre reference.
- `tests/`: pytest checks for calculations, cleaning, comparison, and charts.
- `analysis_output/`: generated CSV/JSON tables and saved run/test logs.
- `analysis_charts/`: generated PNG charts.
- `Music_Listening_Analytics_Data_Analysis_Presentation.pdf`: board presentation for this assignment section.

## Run in PyCharm Terminal

```powershell
python -m pip install -r requirements.txt
python export_analysis_outputs.py
python -m pytest tests\test_analysis_calculations.py --cov=analysis_calculations --cov-report=term-missing --cov-fail-under=60
```

The sample run has 48 accepted records, 1,219 plays, and 77.13 estimated listening hours. The checked test run passed 23 tests with 80.09% coverage.

## Data note

`external_genre_reference_example.csv` is synthetic example data. Replace it with a teacher-approved external dataset when a real external source is required. The comparison describes differences in this sample and does not show cause and effect.
