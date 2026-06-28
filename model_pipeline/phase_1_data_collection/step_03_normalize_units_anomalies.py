import numpy as np
import pandas as pd

def run1_3():
    input_path = "phase_1_data_collection/02_filtered_quality_bioassays.csv"
    output_path = "phase_1_data_collection/03_normalized_cleaned_bioassays.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    print("Pruning experimental anomalies and comments tracking values out of range...")
    if "data_validity_comment" in df.columns:
        anomaly_mask = df["data_validity_comment"].str.contains(
            "Outside typical range", case=False, na=False
        )
        df = df[~anomaly_mask]

    df["standard_value"] = pd.to_numeric(df["standard_value"], errors="coerce")
    df = df.dropna(subset=["standard_value", "canonical_smiles"])

    print("Standardizing variable raw unit frameworks to Nanomolar (nM)...")

    def normalize_to_nanomolar(row):
        value = row["standard_value"]
        unit = str(row["standard_units"]).strip().upper()

        if unit == "NM":
            return value
        elif unit == "M":
            return value * 1e9
        elif unit == "UM":
            return value * 1e3
        elif unit == "MM":
            return value * 1e6
        else:
            return np.nan

    df["ic50_nm"] = df.apply(normalize_to_nanomolar, axis=1)
    df = df.dropna(subset=["ic50_nm"])

    df = df.drop(columns=["standard_value", "standard_units", "data_validity_comment"], errors="ignore")

    print(f"Rows retained after unit and anomaly cleaning: {df.shape[0]}.")

    df.to_csv(output_path, index=False)
    print(f"Normalized dataset saved to '{output_path}'.")
    
if __name__ == "__main__":
    run1_3()