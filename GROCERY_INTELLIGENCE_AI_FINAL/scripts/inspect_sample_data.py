from src.data import load_csv_data
p,s=load_csv_data()
print(f"Products: {len(p)}")
print(f"Sales rows: {len(s)}")
print(f"Date range: {s.date.min().date()} to {s.date.max().date()}")
