"""Prepare the UCI diabetes hospital data for the Big Data project.

This script creates a compact, readable analysis file while retaining the
original data for reproducibility. It is deliberately written with pandas as
the baseline engine; the same operations will later be reproduced in Spark.
"""

from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "diabetic_data.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT = PROCESSED_DIR / "healthcare_cleaned.csv"


def clean_age(value: str) -> str:
    """Convert UCI interval notation such as '[50-60)' to a readable label."""
    return value.replace("[", "").replace(")", " years")


def main() -> None:
    if not RAW.exists():
        raise FileNotFoundError(f"Dataset not found: {RAW}")

    df = pd.read_csv(RAW, na_values=["?"], low_memory=False)

    selected = [
        "encounter_id", "patient_nbr", "race", "gender", "age",
        "admission_type_id", "time_in_hospital", "num_lab_procedures",
        "num_procedures", "num_medications", "number_outpatient",
        "number_emergency", "number_inpatient", "number_diagnoses",
        "diag_1", "diag_2", "diag_3",
        "A1Cresult", "insulin", "diabetesMed", "readmitted",
    ]
    df = df[selected].copy()

    # Unknown gender is not useful for gender comparisons.
    df = df[df["gender"].ne("Unknown/Invalid")].copy()
    df["age_group"] = df["age"].map(clean_age)
    df["readmission_status"] = df["readmitted"].map(
        {"NO": "Not readmitted", ">30": "Readmitted after 30 days", "<30": "Readmitted within 30 days"}
    )

    # Keep missing categorical information explicit for reproducible counts.
    categorical = ["race", "A1Cresult", "insulin", "diabetesMed", "readmission_status"]
    for column in categorical:
        df[column] = df[column].fillna("Unknown")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)

    print(f"Saved: {OUTPUT}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print("Top readmission categories:")
    print(df["readmission_status"].value_counts().to_string())


if __name__ == "__main__":
    main()
