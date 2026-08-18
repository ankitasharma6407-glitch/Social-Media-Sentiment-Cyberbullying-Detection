import pandas as pd

for i in range(1,6):
    try:
        data = pd.read_csv(f"dataset{i}.csv")
        print(f"\n===== DATASET {i} =====")
        print("Columns:", data.columns)
        print(data.head(3))
    except:
        print(f"dataset{i} not found")