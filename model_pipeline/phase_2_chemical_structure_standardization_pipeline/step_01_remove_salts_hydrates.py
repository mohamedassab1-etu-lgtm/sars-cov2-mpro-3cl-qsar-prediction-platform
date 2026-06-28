import pandas as pd
from rdkit import Chem
from rdkit.Chem import SaltRemover
from rdkit.Chem.MolStandardize.rdMolStandardize import LargestFragmentChooser
def run2_1():

    input_path = "phase_1_data_collection/clean_bioassays_sars_cov2_mpro.csv"
    output_path = "phase_2_chemical_structure_standardization_pipeline/01_desalted_fragments.csv"

    print(f"Reading purified input matrix from '{input_path}'...")
    df = pd.read_csv(input_path)

    salt_remover = SaltRemover.SaltRemover()
    fragment_chooser = LargestFragmentChooser()

    modified_count = 0

    def process_salts(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            mol = salt_remover.StripMol(mol)
            mol = fragment_chooser.choose(mol)
            
            if mol is None:
                return None
            
            global modified_count
            if Chem.MolToSmiles(mol) != smiles:
                modified_count += 1
            
            return Chem.MolToSmiles(mol)
        except Exception:
            return None

    print("Removing salts and isolating largest fragments...")
    df["canonical_smiles"] = df["canonical_smiles"].apply(process_salts)

    initial_count = df.shape[0]
    df = df.dropna(subset=["canonical_smiles"])
    print(f"Rows retained after salt/hydrate removal: {df.shape[0]} (Dropped {initial_count - df.shape[0]}, modified {modified_count}).")

    df.to_csv(output_path, index=False)
    print(f"File saved as '{output_path}'.")

if __name__ == "__main__":
    run2_1()