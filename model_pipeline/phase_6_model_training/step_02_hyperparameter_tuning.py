import os
import json
import time
import warnings
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold, ParameterGrid, ParameterSampler, cross_val_score
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.utils.class_weight import compute_sample_weight

from lazypredict.Supervised import REGRESSORS

def run6_2():
    warnings.filterwarnings("ignore")
    os.environ['LGBM_WARNING'] = '0'

    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    test_in = "phase_5_dataset_engineering/03_test_selected.csv"
    leaderboard_in = "phase_6_model_training/Lazy_Screening_Results/01_lazy_screening_leaderboard.csv"
    json_in = "phase_6_model_training/tuning_parameters.json"
    output_dir = "phase_6_model_training/Tuning_Results"
    os.makedirs(output_dir, exist_ok=True)

    print("Chargement des matrices et des résultats de criblage...")
    df_train = pd.read_csv(train_in)
    df_test = pd.read_csv(test_in)
    df_leaderboard = pd.read_csv(leaderboard_in)

    with open(json_in, 'r') as f:
        tuning_params = json.load(f)

    models_to_tune = df_leaderboard[df_leaderboard["R-Squared (R2_ext)"] > 0.5]["Model"].tolist()
    
    models_dict = {}
    for name, model_class in REGRESSORS:
        if name in models_to_tune:
            models_dict[name] = model_class

    print(f"\nModèles qualifiés pour l'optimisation (R2 > 0.5) : {len(models_to_tune)}")
    
    print("\n========================================================================")
    print("ANALYSE DES COMBINAISONS D'HYPERPARAMÈTRES")
    print("========================================================================")
    
    MAX_ITER = 20
    model_iters = {}
    
    for model_name in models_to_tune:
        params = tuning_params.get(model_name, {})
        if params:
            total_possible = len(ParameterGrid(params))
            actual_runs = min(MAX_ITER, total_possible)
            model_iters[model_name] = actual_runs
            print(f"| {model_name:<30} | Total possible: {total_possible:<5} | À tester: {actual_runs:<3} |")
        else:
            model_iters[model_name] = 0
            print(f"| {model_name:<30} | (Aucun paramètre JSON)                  |")

    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]
    bin_cols = [c for c in feature_cols if "Morgan_" in c or "MACCS_" in c]
    cont_cols = [c for c in feature_cols if c not in bin_cols]

    y_train = df_train["pIC50"]
    y_test = df_test["pIC50"]

    print("\nApplication du StandardScaler sur les descripteurs continus...")
    scaler = StandardScaler()
    X_train_final = np.hstack((scaler.fit_transform(df_train[cont_cols]), df_train[bin_cols].values))
    X_test_final = np.hstack((scaler.transform(df_test[cont_cols]), df_test[bin_cols].values))

    print("\nCalcul des Sample Weights pour orienter l'optimisation vers les inactifs...")
    y_classes_temp = np.where(y_train < 5.5, 0, 1)
    sample_weights = compute_sample_weight(class_weight='balanced', y=y_classes_temp)
    fit_params = {'sample_weight': sample_weights}

    print("\n========================================================================")
    print("DÉBUT DE L'OPTIMISATION (SUIVI EN DIRECT)")
    print("========================================================================")

    results = []
    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    for model_name in models_to_tune:
        n_iters = model_iters.get(model_name, 0)
        if n_iters == 0:
            continue
            
        model_class = models_dict[model_name]
        params = tuning_params.get(model_name, {})
        
        print(f"\n--- Optimisation en cours : {model_name} ---")
        
        sampler = list(ParameterSampler(params, n_iter=n_iters, random_state=42))
        
        best_score = -float('inf')
        best_params = None
        
        for i, current_params in enumerate(sampler, 1):
            start_time = time.time()
            print(f"  [Combinaison {i:>2}/{n_iters}] | ", end="")
            try:
                if model_name == "LGBMRegressor":
                    model = model_class(**current_params, verbose=-1, n_jobs=1)
                elif model_name == "XGBRegressor":
                    model = model_class(**current_params, verbosity=0, n_jobs=1)
                elif model_name in ["SVR", "NuSVR"]:
                    model = model_class(**current_params, max_iter=50000)
                else:
                    model = model_class(**current_params)

                try:
                    cv_scores = cross_val_score(model, X_train_final, y_train, cv=cv, scoring='r2', fit_params=fit_params, n_jobs=-1)
                except Exception:
                    cv_scores = cross_val_score(model, X_train_final, y_train, cv=cv, scoring='r2', n_jobs=-1)
                    
                q2 = np.mean(cv_scores)

                try:
                    model.fit(X_train_final, y_train, sample_weight=sample_weights)
                except Exception:
                    model.fit(X_train_final, y_train)

                y_pred = model.predict(X_test_final)
                r2 = r2_score(y_test, y_pred)
                rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                mae = mean_absolute_error(y_test, y_pred)
                
                time_taken = time.time() - start_time
                
                print(f"Q2: {q2:>6.3f} | R2: {r2:>6.3f} | RMSE: {rmse:>6.3f} | MAE: {mae:>6.3f} | Temps: {time_taken:>6.2f}s")
                
                if q2 > best_score:
                    best_score = q2
                    best_params = current_params
            
            except Exception as e:
                print(f"ÉCHEC ({str(e)[:30]}...)")
        
        print(f"  -> Meilleur modèle trouvé (Q2: {best_score:.3f}). Enregistrement des résultats...")
        try:
            if model_name == "LGBMRegressor":
                best_model = model_class(**best_params, verbose=-1, n_jobs=1)
            elif model_name == "XGBRegressor":
                best_model = model_class(**best_params, verbosity=0, n_jobs=1)
            else:
                best_model = model_class(**best_params)

            try:
                best_model.fit(X_train_final, y_train, sample_weight=sample_weights)
            except Exception:
                best_model.fit(X_train_final, y_train)
                
            y_pred = best_model.predict(X_test_final)

            final_r2 = r2_score(y_test, y_pred)
            final_rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            final_mae = mean_absolute_error(y_test, y_pred)
            
            results.append({
                "Model": model_name,
                "Tuned_Q2 (CV)": best_score,
                "Tuned_R2_ext": final_r2,
                "Tuned_RMSE": final_rmse,
                "Tuned_MAE": final_mae,
                "Best_Params": str(best_params)
            })
            
        except Exception as e:
            print(f"  => Échec lors de l'enregistrement final: {e}")

    if results:
        df_results = pd.DataFrame(results)
        df_results = df_results.sort_values(by="Tuned_R2_ext", ascending=False).reset_index(drop=True)
        
        output_path = f"{output_dir}/02_tuned_qsar_leaderboard.csv"
        df_results.to_csv(output_path, index=False)
        
        print("\n========================================================================")
        print(f"OPTIMISATION TERMINÉE. Leaderboard exporté vers '{output_path}'.")
        print("========================================================================")
    else:
        print("\nAucun modèle n'a pu être optimisé.")

if __name__ == "__main__":
    run6_2()