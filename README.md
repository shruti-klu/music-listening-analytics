# Music Listening Analytics: Data Analysis & Calculations

This project covers the assigned **Data analysis & calculations** section. It provides reusable, typed Python functions for top artists, genre share, total listening hours, and monthly listening trends.

## Files
- `analysis_calculations.py`: CSV cleaning and reusable calculation functions.
- `data/listening_history.csv`: sample listening history.
- `tests/test_analysis_calculations.py`: three sample cases for each calculation.
- `sample_output.txt`: output from the supplied sample dataset.
- `Music_Listening_Analytics_Data_Analysis_Presentation.pdf`: board presentation for this section.

## Run in PyCharm
Open the project folder and run in the Terminal:

```powershell
python analysis_calculations.py data/listening_history.csv
python -m unittest discover -s tests -v
```

The code uses Python's standard library, so there are no external packages to install. Listening hours are estimated as `duration_seconds * play_count / 3600`. Genre share is calculated from total plays. The supplied sample is for practice and does not represent real listening behavior.
