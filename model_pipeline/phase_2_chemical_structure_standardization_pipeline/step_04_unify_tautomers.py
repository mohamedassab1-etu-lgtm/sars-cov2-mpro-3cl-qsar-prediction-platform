import pandas as pd
from rdkit import Chem
from rdkit.Chem.MolStandardize.rdMolStandardize import TautomerEnumerator
def run2_4():

    input_path = "phase_2_chemical_structure_standardization_pipeline/03_uncharged_structures.csv"
    output_path = "phase_2_chemical_structure_standardization_pipeline/04_unified_tautomers.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    tautomer_enumerator = TautomerEnumerator()

    index = 1
    shape = df.shape[0]

    def unify_tautomers(smiles):
        nonlocal index
        index += 1
        print(f"Processing row {index}/{shape}: {smiles}")
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            mol = tautomer_enumerator.Canonicalize(mol)
            
            if mol is None:
                return None
            return Chem.MolToSmiles(mol)
        except Exception:
            return None

    print("Unifying dynamic tautomers via canonicalization loops...")
    df["canonical_smiles"] = df["canonical_smiles"].apply(unify_tautomers)

    initial_count = df.shape[0]
    df = df.dropna(subset=["canonical_smiles"])
    print(f"Rows retained after tautomer unification: {df.shape[0]} (Dropped {initial_count - df.shape[0]}).")

    df.to_csv(output_path, index=False)
    print(f"File saved as '{output_path}'.")

if __name__ == "__main__":
    run2_4()