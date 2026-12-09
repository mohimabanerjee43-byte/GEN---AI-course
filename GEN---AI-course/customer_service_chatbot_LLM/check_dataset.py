import pandas as pd

df = pd.read_csv(
    "dataset/dataset.csv",
    encoding="cp1252",
    encoding_errors="replace"
)

print("DATASET COLUMNS:")
print(df.columns.tolist())

print("\nTOTAL QUESTIONS:", len(df))

print("\nQUESTIONS ABOUT COURSES:\n")

for question in df["prompt"].dropna():
    if "course" in str(question).lower():
        print("-", question)