# Start Here (Simple Hindi-English)

## Project ka kaam
Ye Python project music listening history CSV ko padhta hai aur artist, genre, hours aur monthly trend ka hisaab nikalta hai. Saath mein chart, CSV/JSON reports aur automated tests banata hai.

## Folder mein kya hai
- `analysis_calculations.py` — main Python code; calculations aur charts.
- `export_analysis_outputs.py` — ek command se reports/charts banata hai.
- `data/listening_history.csv` — practice listening data.
- `data/external_genre_reference_example.csv` — comparison ke liye example reference data.
- `tests/test_analysis_calculations.py` — code check karne ke tests.
- `requirements.txt` — zaroori Python libraries ki list.

## Apne computer par kaise chalayein
1. ZIP ko extract karein. Extracted `data-analysis-assignment` folder VS Code mein open karein.
2. VS Code mein Terminal > New Terminal kholein. Terminal ke folder mein `analysis_calculations.py` dikhna chahiye.
3. Neeche ke commands ek-ek karke chalayein:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python export_analysis_outputs.py
```

Agar `py` command na chale, to pehle Python 3 install karein, phir terminal dobara kholkar commands chalayein.

4. `analysis_output` folder mein CSV/JSON reports aur run log milenge. `analysis_charts` folder mein PNG charts milenge. `python export_analysis_outputs.py` dobara chalane par ye files phir se ban jayengi.
5. Sirf terminal mein tables dekhne ke liye:

```powershell
python analysis_calculations.py data\listening_history.csv --reference data\external_genre_reference_example.csv
```

## Tests aur coverage
```powershell
python -m pytest tests\test_analysis_calculations.py --cov=analysis_calculations --cov-report=term-missing --cov-fail-under=60
```
Expected result: `23 passed`; coverage lagbhag `80.09%` (machine/library versions ke hisaab se halka antar ho sakta hai). Iska matlab tests ne code ke 60% se zyada hisson ko check kiya.

## Code ka seedha matlab
- CSV padhna aur saaf karna: khali/galat rows aur repeated records handle karta hai.
- Python functions: top artists, genre share, listening hours aur monthly trend nikalte hain.
- Pandas/NumPy: data ko group aur calculate karte hain.
- Seaborn: teen charts banata hai.
- External comparison: local genre share ko alag reference CSV se compare karta hai; ye sirf comparison hai, wajah ya proof nahi.
- Pytest: sample cases par calculations check karta hai.

## Dhyan dene wali baat
Reference CSV sirf example/synthetic data hai. Agar teacher ko asli external source chahiye, to mam se approved dataset/source lekar us CSV ko badlein aur source ka naam report mein likhein. Ye project Spotify se seedha data download nahi karta.

Pehle `data/listening_history.csv` se practice karein. Apna data use karte waqt usi CSV column format ko banaye rakhein.
