import numpy as np
import pandas as pd
def run3_1():

    input_path = "phase_2_chemical_structure_standardization_pipeline/standardized_structures_sars_cov2_mpro.csv"
    output_path = "phase_3_target_labeling/labeled_target_dataset.csv"

    print(f"Reading standardized matrix from '{input_path}'...")
    df = pd.read_csv(input_path)
    
    df = df.dropna(subset=["ic50_nm"])
    df = df[df["ic50_nm"] > 0].copy()

    print("Calculating pIC50 values (-log10 of molar concentration)...")
    df["pIC50"] = -np.log10(df["ic50_nm"] * 1e-9)

    print("Applying strict administrative biochemical limits for tri-class labeling...")

    conditions = [
        (df["ic50_nm"] <= 1000),
        (df["ic50_nm"] > 1000) & (df["ic50_nm"] <= 10000),
        (df["ic50_nm"] > 10000)
    ]

    class_choices = [1, 2, 0]

    df["activity_class"] = np.select(conditions, class_choices, default=np.nan)

    df["activity_class"] = df["activity_class"].astype(int)

    label_map = {1: "Actif", 2: "Intermédiaire", 0: "Inactif"}
    df["activity_label"] = df["activity_class"].map(label_map)

    cols = list(df.columns)
    target_cols = ["ic50_nm", "pIC50", "activity_class", "activity_label"]
    feature_cols = [c for c in cols if c not in target_cols]
    df_final = df[feature_cols + target_cols]

    print("Columns reorganized for optimal readability. Final dataset columns:")
    for col in df_final.columns.tolist():
        print(f" - {col}")

    print(f"\nTotal labeled compounds: {df_final.shape[0]}")
    print("\nTarget Class Distribution:")
    distribution = df_final["activity_label"].value_counts()
    for label, count in distribution.items():
        percentage = (count / df_final.shape[0]) * 100
        print(f" - {label.ljust(15)}: {count} compounds ({percentage:.1f}%)")

    df_final.to_csv(output_path, index=False)
    print(f"\nLabeled target dataset successfully exported to '{output_path}'.")
    
if __name__ == "__main__":
    run3_1()