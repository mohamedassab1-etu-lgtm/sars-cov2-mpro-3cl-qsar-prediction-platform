import pandas as pd
from rdkit import Chem
def run2_2():

    input_path = "phase_2_chemical_structure_standardization_pipeline/01_desalted_fragments.csv"
    output_path = "phase_2_chemical_structure_standardization_pipeline/02_organic_space_filtered.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    ALLOWED_ORGANIC_ELEMENTS = {'C', 'H', 'O', 'N', 'P', 'S', 'F', 'Cl', 'Br', 'I'}

    def enforce_organic_space(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            for atom in mol.GetAtoms():
                if atom.GetSymbol() not in ALLOWED_ORGANIC_ELEMENTS:
                    return None  
            return smiles 
        except Exception:
            return None

    print("Enforcing strict organic space boundaries...")
    df["canonical_smiles"] = df["canonical_smiles"].apply(enforce_organic_space)

    initial_count = df.shape[0]
    df = df.dropna(subset=["canonical_smiles"])
    print(f"Rows retained after organic space filtering: {df.shape[0]} (Dropped {initial_count - df.shape[0]}).")

    df.to_csv(output_path, index=False)
    print(f"File saved as '{output_path}'.")

if __name__ == "__main__":
    run2_2()