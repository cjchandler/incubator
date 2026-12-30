import pandas as pd

sheet_id = "1puF4BhclmPZGzbxEqvdaGAwmdzcX6OHAD21rznOgb5w"
sheet_name = "Sheet1"  # URL-encode if it contains spaces (e.g., "My%20Sheet")

url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
df = pd.read_csv(url)

print(df.head())
