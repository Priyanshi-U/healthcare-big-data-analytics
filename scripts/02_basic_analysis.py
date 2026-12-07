"""Create first healthcare analysis tables and charts using pandas."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "healthcare_cleaned.csv"
OUT = ROOT / "results" / "pandas"


def save_bar(series: pd.Series, title: str, filename: str, color: str = "#2563eb") -> None:
    plt.figure(figsize=(10, 6))
    series.sort_values().plot(kind="barh", color=color)
    plt.title(title)
    plt.xlabel("Number of hospital encounters")
    plt.tight_layout()
    plt.savefig(OUT / filename, dpi=180)
    plt.close()


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError("Run scripts\\01_prepare_data.py first.")

    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)

    age_counts = df["age_group"].value_counts().sort_index()
    gender_counts = df["gender"].value_counts()
    readmission_counts = df["readmission_status"].value_counts()
    stay_by_readmission = df.groupby("readmission_status")["time_in_hospital"].mean().round(2)

    age_counts.to_csv(OUT / "age_group_counts.csv", header=["encounters"])
    gender_counts.to_csv(OUT / "gender_counts.csv", header=["encounters"])
    readmission_counts.to_csv(OUT / "readmission_counts.csv", header=["encounters"])
    stay_by_readmission.to_csv(OUT / "average_stay_by_readmission.csv", header=["average_days"])

    save_bar(age_counts, "Hospital Encounters by Age Group", "age_group_counts.png")
    save_bar(gender_counts, "Hospital Encounters by Gender", "gender_counts.png", "#16a34a")
    save_bar(readmission_counts, "Readmission Categories", "readmission_counts.png", "#dc2626")

    plt.figure(figsize=(9, 6))
    sns.barplot(x=stay_by_readmission.index, y=stay_by_readmission.values, color="#9333ea")
    plt.title("Average Hospital Stay by Readmission Category")
    plt.ylabel("Average stay (days)")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(OUT / "average_stay_by_readmission.png", dpi=180)
    plt.close()

    summary = pd.DataFrame({
        "metric": ["records", "columns", "female_records", "male_records"],
        "value": [len(df), len(df.columns), int(gender_counts.get("Female", 0)), int(gender_counts.get("Male", 0))],
    })
    summary.to_csv(OUT / "summary.csv", index=False)

    print(f"Analysed {len(df):,} healthcare records")
    print("\nAge groups:")
    print(age_counts.to_string())
    print("\nReadmission categories:")
    print(readmission_counts.to_string())
    print("\nAverage stay by readmission category:")
    print(stay_by_readmission.to_string())
    print(f"\nResults saved in: {OUT}")


if __name__ == "__main__":
    main()
