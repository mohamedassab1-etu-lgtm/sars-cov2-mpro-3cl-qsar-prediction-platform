import os
import ast
import time
import warnings
import numpy as np
import pandas as pd
import joblib
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.utils.class_weight import compute_sample_weight

from lazypredict.Supervised import REGRESSORS

def run6_3():
    warnings.filterwarnings("ignore")
    os.environ['LGBM_WARNING'] = '0'

    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    test_in = "phase_5_dataset_engineering/03_test_selected.csv"
    leaderboard_in = "phase_6_model_training/Tuning_Results/02_tuned_qsar_leaderboard.csv"  
    output_dir = "phase_6_model_training/Final_Model"
    os.makedirs(output_dir, exist_ok=True)

    print("========================================================================")
    print("CONSTRUCTION DU MODÈLE QSAR FINAL (AVEC CORRECTION DU BIAIS CHIMIQUE)")
    print("========================================================================")

    print("Analyse du leaderboard pour identifier le meilleur algorithme...")
    df_leaderboard = pd.read_csv(leaderboard_in)
    
    if df_leaderboard.empty:
        print("Erreur: Le leaderboard est vide.")
        return

    best_row = df_leaderboard.iloc[0]
    best_model_name = best_row['Model']
    best_params_str = best_row['Best_Params']
    
    try:
        best_params = ast.literal_eval(best_params_str)
    except (ValueError, SyntaxError):
        print("Erreur lors de la lecture des meilleurs paramètres. Utilisation des paramètres par défaut.")
        best_params = {}

    print(f"\n[VICTOIRE] Meilleur modèle sélectionné : {best_model_name}")
    print(f"[PARAMÈTRES] : {best_params}\n")

    models_dict = dict(REGRESSORS)
    if best_model_name not in models_dict:
        print(f"Erreur : Impossible de trouver la classe pour {best_model_name} dans LazyPredict.")
        return
    model_class = models_dict[best_model_name]

    print("Chargement des matrices d'entraînement et de test...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]
    bin_cols = [c for c in feature_cols if "Morgan_" in c or "MACCS_" in c]
    cont_cols = [c for c in feature_cols if c not in bin_cols]

    y_train = df_train["pIC50"]
    y_test = df_test["pIC50"]

    print("Application du StandardScaler sur les descripteurs continus...")
    scaler = StandardScaler()
    
    X_train_cont_scaled = scaler.fit_transform(df_train[cont_cols])
    X_test_cont_scaled = scaler.transform(df_test[cont_cols])
    
    X_train_final = np.hstack((X_train_cont_scaled, df_train[bin_cols].values))
    X_test_final = np.hstack((X_test_cont_scaled, df_test[bin_cols].values))

    print(f"\nEntraînement de {best_model_name} sur l'ensemble complet des données ({len(X_train_final)} molécules)...")
    start_time = time.time()
    
    if best_model_name == "LGBMRegressor":
        final_model = model_class(**best_params, verbose=-1)
    elif best_model_name == "XGBRegressor":
        final_model = model_class(**best_params, verbosity=0)
    elif best_model_name in ["SVR", "NuSVR"]:
        final_model = model_class(**best_params, max_iter=100000)
    else:
        final_model = model_class(**best_params)

    print("\nCalcul des poids pour forcer l'apprentissage des molécules 'Inactives'...")
    
    y_classes_temp = np.where(y_train < 5.5, 0, 1)
    
    sample_weights = compute_sample_weight(class_weight='balanced', y=y_classes_temp)
    
    print("Ajustement du modèle avec les poids (Sample Weighting)...")
    try:
        final_model.fit(X_train_final, y_train, sample_weight=sample_weights)
    except TypeError:
        print(f"[WARN] {best_model_name} ne supporte pas l'argument 'sample_weight'.")
        print("-> Entraînement standard appliqué en fallback.")
        final_model.fit(X_train_final, y_train)

    time_taken = time.time() - start_time
    print(f"Entraînement terminé en {time_taken:.2f} secondes.\n")

    print("Évaluation sur le set de test externe...")
    y_pred = final_model.predict(X_test_final)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)

    print("-" * 50)
    print(f"R-Squared (R2_ext) : {r2:.4f}")
    print(f"RMSE               : {rmse:.4f}")
    print(f"MAE                : {mae:.4f}")
    print("-" * 50)

    model_path = f"{output_dir}/best_qsar_model.pkl"
    scaler_path = f"{output_dir}/qsar_scaler.pkl"
    
    joblib.dump(final_model, model_path)
    joblib.dump(scaler, scaler_path)
    print(f"\n[SAUVEGARDE] Modèle exporté vers : {model_path}")
    print(f"[SAUVEGARDE] Scaler exporté vers : {scaler_path}")

    print("Génération du graphique de dispersion...")
    plt.figure(figsize=(8, 8))
    plt.scatter(y_test, y_pred, alpha=0.6, edgecolors='w', linewidth=0.5, color='#1f77b4')
    
    min_val = min(y_test.min(), y_pred.min()) - 0.5
    max_val = max(y_test.max(), y_pred.max()) + 0.5
    plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Perfect Prediction (y=x)')
    
    plt.xlabel('Valeurs Expérimentales (pIC50)', fontsize=12)
    plt.ylabel('Valeurs Prédites (pIC50)', fontsize=12)
    plt.title(f'Prédictions QSAR: Modèle Final ({best_model_name})\n$R^2$ = {r2:.3f} | RMSE = {rmse:.3f}', fontsize=14)
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    
    plot_path = f"{output_dir}/actual_vs_predicted.png"
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"[SAUVEGARDE] Graphique exporté vers : {plot_path}")
    
    print("\n========================================================================")
    print("PIPELINE D'ENTRAÎNEMENT ACHEVÉ AVEC SUCCÈS")
    print("========================================================================")

if __name__ == "__main__":
    run6_3()