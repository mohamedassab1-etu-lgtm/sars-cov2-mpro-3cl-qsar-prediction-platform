import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.manifold import TSNE
from sklearn.metrics import pairwise_distances
def run5_4():

    train_in = "phase_5_dataset_engineering/03_train_selected.csv"
    output_dir = "phase_5_dataset_engineering/EDA_Outputs"

    import os
    os.makedirs(output_dir, exist_ok=True)

    print("Loading selected feature matrix for EDA...")
    df_train = pd.read_csv(train_in)

    print("Running t-SNE dimensional compression...")
    metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                    "ic50_nm", "pIC50", "activity_class", "activity_label"]
    feature_cols = [c for c in df_train.columns if c not in metadata_cols]

    X_features = df_train[feature_cols]

    tsne = TSNE(n_components=2, perplexity=30, random_state=42, init='pca', learning_rate='auto')
    tsne_results = tsne.fit_transform(X_features)

    df_tsne_export = pd.DataFrame({
        "TSNE_1": tsne_results[:, 0],
        "TSNE_2": tsne_results[:, 1],
        "Activity_Label": df_train["activity_label"],
        "SMILES": df_train["standardized_isomeric_smiles"]
    })
    
    tsne_csv_path = f"{output_dir}/04_tsne_coordinates.csv"
    df_tsne_export.to_csv(tsne_csv_path, index=False)
    print(f"[EXPORT] t-SNE coordinates saved to: {tsne_csv_path}")

    df_train['tsne_1'] = tsne_results[:, 0]
    df_train['tsne_2'] = tsne_results[:, 1]

    plt.figure(figsize=(10, 8))
    sns.scatterplot(
        x='tsne_1', y='tsne_2',
        hue='activity_label',
        palette={'Actif': '#2ca02c', 'Intermédiaire': '#ff7f0e', 'Inactif': '#1f77b4'},
        data=df_train,
        alpha=0.7,
        s=30
    )
    plt.title("t-SNE Visualization of SARS-CoV-2 Mpro Inhibitor Chemical Space")
    plt.xlabel("t-SNE Dimension 1")
    plt.ylabel("t-SNE Dimension 2")
    plt.legend(title="Biological Activity")
    plt.tight_layout()
    tsne_plot_path = f"{output_dir}/tsne_chemical_space.png"
    plt.savefig(tsne_plot_path, dpi=300)
    print(f"t-SNE plot generated: {tsne_plot_path}")

    print("Calculating SALI Structure-Activity Landscape (Activity Cliffs)...")

    binary_cols = [c for c in feature_cols if "Morgan_" in c or "MACCS_" in c]

    if len(binary_cols) > 0:
        X_bin = df_train[binary_cols].values
        
        jaccard_dist = pairwise_distances(X_bin, metric='jaccard')
        tanimoto_sim = 1 - jaccard_dist
        
        pIC50_values = df_train['pIC50'].values
        pIC50_diff = np.abs(pIC50_values[:, None] - pIC50_values[None, :])
        
        sali_matrix = pIC50_diff / (1 - tanimoto_sim + 0.001)
        
        upper_tri = np.triu_indices_from(sali_matrix, k=1)
        cliff_indices = np.argsort(sali_matrix[upper_tri])[::-1]
        
        top_n = 50
        cliff_data = []
        
        for idx in cliff_indices[:top_n]:
            i = upper_tri[0][idx]
            j = upper_tri[1][idx]
            
            cliff_data.append({
                "Molecule_1_ID": df_train.iloc[i]["standardized_InChIKey_Block1"],
                "Molecule_2_ID": df_train.iloc[j]["standardized_InChIKey_Block1"],
                "Molecule_1_pIC50": df_train.iloc[i]["pIC50"],
                "Molecule_2_pIC50": df_train.iloc[j]["pIC50"],
                "Tanimoto_Similarity": tanimoto_sim[i, j],
                "SALI_Score": sali_matrix[i, j]
            })
        
        df_cliffs = pd.DataFrame(cliff_data)
        cliffs_path = f"{output_dir}/04_sali_activity_cliffs.csv"
        
        df_cliffs.to_csv(cliffs_path, index=False)
        print(f"[EXPORT] SALI Activity Cliffs saved to: {cliffs_path}")
    else:
        print("Warning: No binary fingerprints retained after selection. Skipping SALI analysis.")

    print("\nEDA artifacts generated successfully.")

if __name__ == "__main__":
    run5_4()