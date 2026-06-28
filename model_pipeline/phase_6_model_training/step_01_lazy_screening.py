import os
import time
import warnings
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold, cross_val_score
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from lazypredict.Supervised import REGRESSORS
    
def run6_1():
    warnings.filterwarnings("ignore")

    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    test_in = "phase_5_dataset_engineering/03_test_selected.csv"
    output_dir = "phase_6_model_training/Lazy_Screening_Results"
    os.makedirs(output_dir, exist_ok=True)

    print("Chargement des matrices pour le criblage QSAR personnalisé...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]
    
    bin_cols = [c for c in feature_cols if "Morgan_" in c or "MACCS_" in c]
    cont_cols = [c for c in feature_cols if c not in bin_cols]

    y_train = df_train["pIC50"]
    y_test = df_test["pIC50"]

    print(f"Préparation des descripteurs : {len(cont_cols)} Continus, {len(bin_cols)} Binaires.")
    print("Normalisation (StandardScaler) appliquée UNIQUEMENT aux descripteurs continus...\n")
    
    scaler = StandardScaler()
    
    X_train_cont_scaled = scaler.fit_transform(df_train[cont_cols])
    X_train_bin = df_train[bin_cols].values
    X_train_final = np.hstack((X_train_cont_scaled, X_train_bin))
    
    X_test_cont_scaled = scaler.transform(df_test[cont_cols])
    X_test_bin = df_test[bin_cols].values
    X_test_final = np.hstack((X_test_cont_scaled, X_test_bin))

    models_to_train = {}
    for name, model_class in REGRESSORS:
        if name not in ["GammaRegressor", "TweedieRegressor", "GeneralizedLinearRegressor", "QuantileRegressor"]:
            try:
                models_to_train[name] = model_class()
            except Exception:
                pass 

    print("=========================================================================================")
    print(f"DÉBUT DU CRIBLAGE QSAR : {len(models_to_train)} Algorithmes")
    print("=========================================================================================")
    
    print(f"| {'Modèle':<30} | {'R2_ext':>6} | {'Q2 (CV)':>7} | {'RMSE':>6} | {'MAE':>6} | {'Temps (s)':>9} |")
    print("-" * 89)

    results = []
    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    for name, model in models_to_train.items():
        print(f"| {name:<30} | ", end="", flush=True)
        
        start_time = time.time()
        try:
            cv_scores = cross_val_score(model, X_train_final, y_train, cv=cv, scoring='r2', n_jobs=-1)
            q2_score = np.mean(cv_scores)

            model.fit(X_train_final, y_train)

            y_pred = model.predict(X_test_final)

            r2 = r2_score(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            mae = mean_absolute_error(y_test, y_pred)
            time_taken = time.time() - start_time
            
            print(f"{r2:>6.3f} | {q2_score:>7.3f} | {rmse:>6.3f} | {mae:>6.3f} | {time_taken:>9.2f} |")

            results.append({
                "Model": name,
                "R-Squared (R2_ext)": r2,
                "Cross-Validated R2 (Q2)": q2_score,
                "RMSE": rmse,
                "MAE": mae,
                "Time Taken (s)": time_taken
            })

        except Exception as e:
            print(f"{'---':>6} | {'---':>7} | {'---':>6} | {'---':>6} | {'---':>9} | (Échec)")
            continue

    print("-" * 89)

    df_results = pd.DataFrame(results)
    df_results = df_results.sort_values(by="R-Squared (R2_ext)", ascending=False).reset_index(drop=True)

    output_path = f"{output_dir}/01_lazy_screening_leaderboard.csv"
    df_results.to_csv(output_path, index=False)

    print("\n=========================================================================================")
    print("CRIBLAGE TERMINÉ AVEC SUCCÈS")
    print("=========================================================================================")
    print(f"Leaderboard complet exporté vers '{output_path}'.")

if __name__ == "__main__":
    run6_1()