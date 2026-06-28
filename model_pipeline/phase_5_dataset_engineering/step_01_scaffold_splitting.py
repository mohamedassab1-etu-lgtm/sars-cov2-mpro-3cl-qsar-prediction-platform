import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.model_selection import GroupShuffleSplit
def run5_1():

    input_path = "phase_4_molecular_vectorization/master_feature_matrix.csv"
    train_out = "phase_5_dataset_engineering/01_train_matrix.csv"
    test_out = "phase_5_dataset_engineering/01_test_matrix.csv"

    print(f"Loading master feature matrix from '{input_path}'...")
    df = pd.read_csv(input_path)

    print("Calculating Bemis-Murcko Scaffolds for data partitioning...")
    def get_scaffold(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol:
                core = MurckoScaffold.GetScaffoldForMol(mol)
                return Chem.MolToSmiles(core)
        except Exception:
            pass
        return None

    df["scaffold_smiles"] = df["standardized_isomeric_smiles"].apply(get_scaffold)
    df["scaffold_smiles"] = df["scaffold_smiles"].fillna("linear_backbone")

    print("Executing Scaffold-Based Data Split (80/20)...")
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    train_idx, test_idx = next(splitter.split(df, groups=df["scaffold_smiles"]))

    df_train = df.iloc[train_idx].copy()
    df_test = df.iloc[test_idx].copy()

    df_train = df_train.drop(columns=["scaffold_smiles"])
    df_test = df_test.drop(columns=["scaffold_smiles"])

    print(f"Training Set Size: {df_train.shape[0]} compounds")
    print(f"Testing Set Size: {df_test.shape[0]} compounds")
    print("No identical core scaffolds exist in both the Train and Test datasets.")

    df_train.to_csv(train_out, index=False)
    df_test.to_csv(test_out, index=False)
    print(f"Train and Test matrices exported to '{train_out}' and '{test_out}'.")

if __name__ == "__main__":
    run5_1()