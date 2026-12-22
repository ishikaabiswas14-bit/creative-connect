import pandas as pd

df = pd.read_csv('data/raw/Top_500_Indian_Cities.csv')

print("DATASET OVERVIEW")
print("=" * 60)
print(f"Total cities: {len(df)}")
print(f"Columns: {df.columns.tolist()}")
print("\nFirst 5 rows:")
print(df.head())
print("\nColumn names:")
for col in df.columns:
    print(f"  - {col}")