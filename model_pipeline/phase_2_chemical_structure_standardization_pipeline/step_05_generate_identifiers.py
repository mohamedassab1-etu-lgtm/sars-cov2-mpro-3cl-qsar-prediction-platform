import pandas as pd
from rdkit import Chem
from rdkit.Chem import inchi
def run2_5():

    input_path = "phase_2_chemical_structure_standardization_pipeline/04_unified_tautomers.csv"
    output_path = "phase_2_chemical_structure_standardization_pipeline/standardized_structures_sars_cov2_mpro.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    def generate_identifiers(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return pd.Series([None, None])
                
            canonical_isomeric_smiles = Chem.MolToSmiles(mol, isomericSmiles=True)
            
            inchikey = inchi.MolToInchiKey(mol)
            inchikey_block1 = inchikey.split("-")[0] if inchikey else None
            
            if not canonical_isomeric_smiles or not inchikey_block1:
                return pd.Series([None, None])

            return pd.Series([canonical_isomeric_smiles, inchikey_block1])
        except Exception:
            return pd.Series([None, None])

    print("Generating High-Integrity Structural Identifiers...")
    identifier_results = df["canonical_smiles"].apply(generate_identifiers)

    df[["standardized_isomeric_smiles", "standardized_InChIKey_Block1"]] = identifier_results
    df = df.drop(columns=["canonical_smiles"])

    initial_count = df.shape[0]
    df = df.dropna(subset=["standardized_isomeric_smiles", "standardized_InChIKey_Block1"])

    print("Executing row deduplication sanity check...")
    final_row_count = df.shape[0]
    df = df.drop_duplicates(subset=["standardized_InChIKey_Block1"])
    dedup_count = final_row_count - df.shape[0]

    print(f"Rows retained after generating InChIKey Block1: {final_row_count} (Dropped {initial_count - final_row_count}).")

    print(f"Rows retained after deduplication: {df.shape[0]} (Dropped {dedup_count} duplicates).")

    df.to_csv(output_path, index=False)
    print(f"Standardized pipeline data successfully exported to '{output_path}'.")

if __name__ == "__main__":
    run2_5()