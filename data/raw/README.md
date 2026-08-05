# Raw data location

Place the 18 extracted Synthea CSV files in this folder. Use:

```powershell
python scripts/prepare_data.py --source "C:\path\to\synthea_sample_data_csv_latest.zip"
```

Raw CSVs are intentionally excluded from Git. Keep them immutable; perform cleaning in Pandas and write derived data to `data/interim` or `data/processed`.
