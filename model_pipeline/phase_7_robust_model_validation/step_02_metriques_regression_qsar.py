import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

def run7_2():
    test_in = "phase_7_robust_model_validation/Resultats/01_test_set_with_AD.csv"
    model_path = "phase_6_model_training/Final_Model/best_qsar_model.pkl"
    output_dir = "phase_7_robust_model_validation/Resultats"

    print("Chargement du Modèle Champion et de l'ensemble de Test (avec flags AD)...")
    df_test = pd.read_csv(test_in)
    champion = joblib.load(model_path)

    df_id = df_test[df_test["Applicability_Domain"] == "Inside (ID)"]
    print(f"Évaluation sur {df_id.shape[0]} molécules In-Domain (exclusion des extrapolations dangereuses)...")

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label", 
                    "AD_Distance", "Applicability_Domain"]
    feature_cols = [c for c in df_id.columns if c not in metadata_cols]

    X_test_id = df_id[feature_cols]
    y_test_id = df_id["pIC50"]

    print("Génération des prédictions continues...")
    y_pred = champion.predict(X_test_id)

    r2_ext = r2_score(y_test_id, y_pred)
    rmse_ext = np.sqrt(mean_squared_error(y_test_id, y_pred))
    mae_ext = mean_absolute_error(y_test_id, y_pred)

    print("\n==============================================================================")
    print("VALIDATION EXTERNE QSAR (MÉTRIQUES IN-DOMAIN)")
    print("==============================================================================")
    print(f"R-Squared Externe (R2_ext) : {r2_ext:.4f}")
    print(f"RMSE Externe (RMSE_ext)    : {rmse_ext:.4f}")
    print(f"MAE Externe                : {mae_ext:.4f}")

    plt.figure(figsize=(8, 8))
    plt.scatter(y_test_id, y_pred, alpha=0.7, color='#2ca02c', edgecolor='black')
    plt.plot([y_test_id.min(), y_test_id.max()], [y_test_id.min(), y_test_id.max()], 'r--', lw=2, label="Ligne d'égalité (Précision Parfaite)")

    plt.title(f"Validation Externe (In-Domain uniquement)\nR² = {r2_ext:.3f} | RMSE = {rmse_ext:.3f}")
    plt.xlabel("pIC50 Expérimental (In-Vitro)")
    plt.ylabel("pIC50 Prédit (Modèle Champion)")
    plt.legend()
    plt.grid(True, alpha=0.3)

    plot_path = f"{output_dir}/02_scatter_plot_regression.png"
    plt.savefig(plot_path, dpi=300)
    print(f"\nGraphique de dispersion généré : '{plot_path}'.")

if __name__ == "__main__":
    run7_2()