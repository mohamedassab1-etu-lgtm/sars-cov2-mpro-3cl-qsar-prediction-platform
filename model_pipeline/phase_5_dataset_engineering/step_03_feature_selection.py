import pandas as pd
from sklearn.feature_selection import SelectKBest, chi2, RFECV
from sklearn.ensemble import RandomForestClassifier
def run5_3():

    train_in = "phase_5_dataset_engineering/02_train_pruned.csv"
    test_in = "phase_5_dataset_engineering/02_test_pruned.csv"
    train_out = "phase_5_dataset_engineering/03_train_selected.csv"
    test_out = "phase_5_dataset_engineering/03_test_selected.csv"

    print("Loading pruned datasets...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]

    X_train = df_train[feature_cols]
    y_train = df_train["activity_class"]

    print("Executing Statistical Filter Stage (SelectKBest)...")

    k_best = min(400, len(feature_cols))
    selector = SelectKBest(score_func=chi2, k=k_best)
    kbest_mask = selector.get_support()
    kbest_features = [feature_cols[i] for i, selected in enumerate(kbest_mask) if selected]

    print(f"Filter stage isolated the top {k_best} statistical features. Proceeding to Wrapper evaluation...")

    print("Executing RFECV with Random Forest Core (optimizing Macro F1)...")
    rf = RandomForestClassifier(n_estimators=50, class_weight='balanced', random_state=42, n_jobs=-1)

    rfecv = RFECV(estimator=rf, step=10, cv=3, scoring='f1_macro', n_jobs=-1)
    rfecv.fit(X_train[kbest_features], y_train)

    final_features = [kbest_features[i] for i, selected in enumerate(rfecv.support_) if selected]

    print(f"Optimal number of features determined by Random Forest CV: {len(final_features)}")

    final_columns = metadata_cols + final_features
    df_train_selected = df_train[final_columns]
    df_test_selected = df_test[final_columns]

    df_train_selected.to_csv(train_out, index=False)
    df_test_selected.to_csv(test_out, index=False)
    print(f"Optimal modeling matrices exported to '{train_out}' and '{test_out}'.")

if __name__ == "__main__":
    run5_3()