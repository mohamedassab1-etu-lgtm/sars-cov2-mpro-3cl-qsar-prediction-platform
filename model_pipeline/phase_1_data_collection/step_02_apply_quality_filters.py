import pandas as pd
def run1_2():

    input_path = "phase_1_data_collection/01_raw_bioactivity_data.csv"
    output_path = "phase_1_data_collection/02_filtered_quality_bioassays.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    print("Applying strict multi-level target and relational quality filters...")

    df_filtered = df[
        (df["target_type"] == "SINGLE PROTEIN") &
        (df["standard_type"] == "IC50") &
        (df["standard_relation"] == "\'=\'")
    ].copy()

    df_final = df_filtered.drop(columns=["standard_relation", "standard_type", "target_type"], errors="ignore")

    print(f"Rows retained after quality filtering: {df_final.shape[0]} (Dropped {df.shape[0] - df_final.shape[0]} noisy assays).")
        
    df_final.to_csv(output_path, index=False)
    print(f"Filtered bioassays saved to '{output_path}'.")

if __name__ == "__main__":
    run1_2()