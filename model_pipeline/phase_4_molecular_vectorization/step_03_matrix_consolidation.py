import pandas as pd
def run4_3():

    labels_path = "phase_3_target_labeling/labeled_target_dataset.csv"
    binary_path = "phase_4_molecular_vectorization/01_binary_fingerprints.csv"
    continuous_path = "phase_4_molecular_vectorization/02_continuous_descriptors.csv"
    output_path = "phase_4_molecular_vectorization/master_feature_matrix.csv"

    print("Loading component matrices...")
    df_labels = pd.read_csv(labels_path)
    df_binary = pd.read_csv(binary_path)
    df_continuous = pd.read_csv(continuous_path)

    print("Executing post-calculation matrix consolidation on continuous descriptors...")
    inchikey_col = df_continuous["standardized_InChIKey_Block1"]
    df_cont_features = df_continuous.drop(columns=["standardized_InChIKey_Block1"])

    df_cont_features = df_cont_features.apply(pd.to_numeric, errors='coerce')

    missing_ratio = df_cont_features.isna().mean()

    threshold = 0.05
    cols_to_keep = missing_ratio[missing_ratio <= threshold].index
    df_cont_cleaned = df_cont_features[cols_to_keep].copy()
    dropped_cols = len(df_cont_features.columns) - len(cols_to_keep)

    df_cont_cleaned = df_cont_cleaned.fillna(df_cont_cleaned.median())

    df_cont_cleaned.insert(0, "standardized_InChIKey_Block1", inchikey_col)

    print("Merging Target Labels, Binary Arrays, and Cleaned Continuous Arrays...")

    df_master = pd.merge(df_labels, df_binary, on="standardized_InChIKey_Block1", how="inner")

    df_master = pd.merge(df_master, df_cont_cleaned, on="standardized_InChIKey_Block1", how="inner")

    print(f"Total Molecules Vectorized: {df_master.shape[0]}")
    print(f"Continuous Descriptors calculated: {len(df_continuous.columns) - 1}")
    print(f"Continuous Descriptors dropped (>5% Missingness): {dropped_cols}")
    print(f"Continuous Descriptors retained: {len(cols_to_keep)}")
    print(f"Binary Features retained (Morgan + MACCS): 2214")
    print(f"Final Dimensionality (Total Columns): {df_master.shape[1]}")

    df_master.to_csv(output_path, index=False)
    print(f"\nFinal Master Feature Matrix ($X, y$) exported to '{output_path}'.")
    
if __name__ == "__main__":
    run4_3()