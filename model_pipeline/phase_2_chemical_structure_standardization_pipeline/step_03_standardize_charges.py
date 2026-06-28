import pandas as pd
from rdkit import Chem
from rdkit.Chem.MolStandardize.rdMolStandardize import Uncharger
def run2_3():

    input_path = "phase_2_chemical_structure_standardization_pipeline/02_organic_space_filtered.csv"
    output_path = "phase_2_chemical_structure_standardization_pipeline/03_uncharged_structures.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    uncharger = Uncharger()

    def standardize_charges(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            mol = uncharger.uncharge(mol)
            
            if mol is None:
                return None
            return Chem.MolToSmiles(mol)
        except Exception:
            return None

    print("Standardizing charge states and neutralizing molecules...")
    df["canonical_smiles"] = df["canonical_smiles"].apply(standardize_charges)

    initial_count = df.shape[0]
    df = df.dropna(subset=["canonical_smiles"])
    print(f"Rows retained after charge neutralization: {df.shape[0]} (Dropped {initial_count - df.shape[0]}).")

    df.to_csv(output_path, index=False)
    print(f"File saved as '{output_path}'.")

if __name__ == "__main__":
    run2_3()