# T20 World Cup Sample Analysis

A small Python project that demonstrates player and team summaries from `t20_dataset.csv`. The included CSV has 11 sample rows, so its charts are an example of the workflow rather than a complete tournament analysis.

## Run in a Python terminal

Python 3.10 or newer is recommended.

```powershell
python -m pip install -r requirements.txt
python analyze.py
```

The command reads the included CSV and writes player run totals, wicket totals, team run totals, and charts to `reports/`.

Choose another input file or output folder:

```powershell
python analyze.py --input path\to\matches.csv --output reports\custom
```

The CSV needs these columns: `player`, `team`, `runs`, `balls`, and `wickets`. Strike rate is calculated as `runs / balls × 100`; rows with zero balls are rejected.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

The original `t20_analysis.ipynb` is also available for exploring the same sample in Google Colab.
