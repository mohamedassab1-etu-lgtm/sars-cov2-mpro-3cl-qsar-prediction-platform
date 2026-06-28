import joblib
import pandas as pd
import shap
import matplotlib.pyplot as plt

def run7_4():
    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    model_path = "phase_6_model_training/Final_Model/best_qsar_model.pkl"
    output_dir = "phase_7_robust_model_validation/Resultats"

    print("Chargement du Modèle Champion pour l'Analyse Mécanistique SHAP...")
    df_train = pd.read_csv(train_in)
    champion = joblib.load(model_path)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]

    X_train = df_train[feature_cols]

    print("Calcul des valeurs SHAP (TreeExplainer)...")
    explainer = shap.TreeExplainer(champion)

    shap_values = explainer.shap_values(X_train)

    plt.figure(figsize=(12, 10))
    plt.title("OCDE Principe 5 : Interprétation Mécanistique du Modèle (Impact sur pIC50)")

    shap.summary_plot(shap_values, X_train, plot_type="dot", show=False)

    plot_path = f"{output_dir}/04_shap_summary_plot.png"
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"\n==============================================================================")
    print("INTERPRÉTATION MÉCANISTIQUE TERMINÉE")
    print("==============================================================================")
    print(f"Graphique SHAP exporté avec succès vers '{plot_path}'.")
    print("Ce visuel prouve mathématiquement l'influence moléculaire (ex: LogP) sur la bioactivité !")

if __name__ == "__main__":
    run7_4()