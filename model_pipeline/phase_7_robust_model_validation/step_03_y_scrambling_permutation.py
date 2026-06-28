import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import permutation_test_score, KFold

def run7_3():
    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    model_path = "phase_6_model_training/Final_Model/best_qsar_model.pkl"
    output_dir = "phase_7_robust_model_validation/Resultats"

    print("Chargement des données d'entraînement pour le test de Y-Scrambling...")
    df_train = pd.read_csv(train_in)
    champion = joblib.load(model_path)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]

    X_train = df_train[feature_cols]
    y_train = df_train["pIC50"]

    print("Exécution de 100 boucles de permutation (Mélange de la cible pIC50)...")
    print("Cela peut prendre quelques minutes en fonction de l'algorithme Champion...")

    cv = KFold(n_splits=3, shuffle=True, random_state=42)

    score_true, permuted_scores, pvalue = permutation_test_score(
        champion, X_train, y_train, scoring='r2', cv=cv, 
        n_permutations=100, n_jobs=-1, random_state=42, verbose=3
    )

    mean_scrambled = np.mean(permuted_scores)
    std_scrambled = np.std(permuted_scores)
    z_score = (score_true - mean_scrambled) / std_scrambled

    print("\n==============================================================================")
    print("RÉSULTATS DU Y-SCRAMBLING (TEST DE PERMUTATION)")
    print("==============================================================================")
    print(f"R2 CV Réel du Modèle          : {score_true:.4f}")
    print(f"R2 Moyen Brouillé (Scrambled) : {mean_scrambled:.4f}")
    print(f"P-Value Statistique           : {pvalue:.5f}")
    print(f"Distance Z-Score              : {z_score:.2f}")

    if z_score > 3.0:
        print("-> SUCCÈS : Z > 3.0. Le modèle s'échappe totalement du bruit de fond.")
    else:
        print("-> ALERTE : Z < 3.0. Risque de corrélation fortuite détecté.")

    plt.figure(figsize=(10, 6))
    plt.hist(permuted_scores, bins=20, density=True, alpha=0.7, color='gray', label='Scores R2 Brouillés (Bruit)')
    plt.axvline(score_true, color='red', linestyle='dashed', linewidth=2, label=f'R2 Réel\nZ-Score: {z_score:.2f}')
    plt.axvline(mean_scrambled, color='blue', linestyle='dashed', linewidth=2, label='Moyenne du Bruit')

    plt.title("Test de Permutation Y-Scrambling (Validation du R²)")
    plt.xlabel("Score R-Squared (R²)")
    plt.ylabel("Densité")
    plt.legend(loc='upper left')
    plt.grid(True, alpha=0.3)

    plot_path = f"{output_dir}/03_y_scrambling_zscore.png"
    plt.savefig(plot_path, dpi=300)
    print(f"Graphique d'intersection sauvegardé : '{plot_path}'.")
    
if __name__ == "__main__":
    run7_3()