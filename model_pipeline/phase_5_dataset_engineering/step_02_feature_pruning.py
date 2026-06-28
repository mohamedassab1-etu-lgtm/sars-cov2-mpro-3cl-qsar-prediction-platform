import pandas as pd
import numpy as np
def run5_2():

    train_in = "phase_5_dataset_engineering/01_train_matrix.csv"
    test_in = "phase_5_dataset_engineering/01_test_matrix.csv"
    train_out = "phase_5_dataset_engineering/02_train_pruned.csv"
    test_out = "phase_5_dataset_engineering/02_test_pruned.csv"

    print("Loading partitioned datasets...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    binary_cols = [c for c in df_train.columns if "Morgan_" in c or "MACCS_" in c]
    continuous_cols = [c for c in df_train.columns if c not in metadata_cols + binary_cols]

    df_train[continuous_cols] = df_train[continuous_cols].apply(pd.to_numeric, errors='coerce')
    df_test[continuous_cols] = df_test[continuous_cols].apply(pd.to_numeric, errors='coerce')

    print(f"Initial Features - Binary: {len(binary_cols)} | Continuous: {len(continuous_cols)}")

    print("Applying Low Variance Filters...")
    train_cont = df_train[continuous_cols]
    cont_var = train_cont.var()
    valid_cont_cols = cont_var[cont_var > 0.0].index.tolist()

    train_bin = df_train[binary_cols]
    bin_var = train_bin.var()
    valid_bin_cols = bin_var[bin_var > 0.16].index.tolist()

    print(f"Retained after Variance Filter - Binary: {len(valid_bin_cols)} | Continuous: {len(valid_cont_cols)}")

    print("Detecting and eliminating highly correlated continuous descriptors...")
    corr_matrix = df_train[valid_cont_cols].corr().abs()

    upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))

    to_drop_corr = [column for column in upper.columns if any(upper[column] > 0.85)]
    final_cont_cols = [c for c in valid_cont_cols if c not in to_drop_corr]

    print(f"Dropped {len(to_drop_corr)} continuous features due to multicollinearity (|r| > 0.85).")

    final_columns = metadata_cols + valid_bin_cols + final_cont_cols

    df_train_pruned = df_train[final_columns]
    df_test_pruned = df_test[final_columns]

    print(f"\nFinal Feature Count per molecule ready for Selection: {len(valid_bin_cols) + len(final_cont_cols)}")

    df_train_pruned.to_csv(train_out, index=False)
    df_test_pruned.to_csv(test_out, index=False)
    print(f"Pruned datasets exported to '{train_out}' and '{test_out}'.")

if __name__ == "__main__":
    run5_2()