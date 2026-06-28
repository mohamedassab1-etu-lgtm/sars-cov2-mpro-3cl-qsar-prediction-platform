import os
import pandas as pd
import numpy as np
from sklearn.metrics import pairwise_distances

def run7_1():
    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    test_in = "phase_5_dataset_engineering/03_test_selected.csv"
    output_dir = "phase_7_robust_model_validation/Resultats"
    os.makedirs(output_dir, exist_ok=True)

    print("Chargement des matrices pour le calcul du Domaine d'Applicabilité (AD)...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)

    bin_cols = [c for c in df_train.columns if "Morgan_" in c or "MACCS_" in c]

    if len(bin_cols) == 0:
        raise ValueError("Aucune empreinte binaire trouvée. L'AD nécessite des descripteurs structuraux.")

    X_train_bin = df_train[bin_cols].astype(bool)
    X_test_bin = df_test[bin_cols].astype(bool)

    print("Calcul de la distance de Tanimoto (Jaccard) pour l'ensemble d'entraînement...")
    train_dist = pairwise_distances(X_train_bin.to_numpy(dtype=bool), metric='jaccard')

    k_neighbors = 5
    train_k_dist = np.sort(train_dist, axis=1)[:, 1:k_neighbors+1].mean(axis=1)

    D_c = np.mean(train_k_dist) + (0.5 * np.std(train_k_dist))
    print(f"Seuil du Domaine d'Applicabilité (D_c) calculé : {D_c:.4f}")

    print("Évaluation des molécules de Test face au Domaine...")
    test_to_train_dist = pairwise_distances(X_test_bin.to_numpy(dtype=bool), X_train_bin.to_numpy(dtype=bool), metric='jaccard')
    test_k_dist = np.sort(test_to_train_dist, axis=1)[:, 0:k_neighbors].mean(axis=1)

    df_test["AD_Distance"] = test_k_dist
    df_test["Applicability_Domain"] = np.where(test_k_dist <= D_c, "Inside (ID)", "Outside (OOD)")

    in_domain = df_test[df_test["Applicability_Domain"] == "Inside (ID)"].shape[0]
    out_domain = df_test[df_test["Applicability_Domain"] == "Outside (OOD)"].shape[0]

    output_path = f"{output_dir}/01_test_set_with_AD.csv"
    df_test.to_csv(output_path, index=False)

    print("\n==============================================================================")
    print("RÉSUMÉ DU DOMAINE D'APPLICABILITÉ")
    print("==============================================================================")
    print(f"Molécules de Test DANS LE DOMAINE (Fiables) : {in_domain}")
    print(f"Molécules de Test HORS DOMAINE (Rejetées)   : {out_domain}")
    print(f"Fichier exporté vers '{output_path}'.")
    
if __name__ == "__main__":
    run7_1()