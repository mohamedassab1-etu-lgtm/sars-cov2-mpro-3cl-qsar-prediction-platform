import pandas as pd
from rdkit import Chem
from rdkit.Chem import inchi
def run1_4():

    input_path = "phase_1_data_collection/03_normalized_cleaned_bioassays.csv"
    output_path = "phase_1_data_collection/clean_bioassays_sars_cov2_mpro.csv"

    print(f"Reading intermediate data from '{input_path}'...")
    df = pd.read_csv(input_path)

    print("Generating cross-platform index anchors via InChIKey Block 1...")

    def generate_inchikey_block1(smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol:
                inchikey = inchi.MolToInchiKey(mol)
                return inchikey.split("-")[0]
        except Exception:
            pass
        return None

    df["InChIKey_Block1"] = df["canonical_smiles"].apply(generate_inchikey_block1)
    df = df.dropna(subset=["InChIKey_Block1"])

    def resolve_multi_assay_duplicates(group):

        if len(group) == 1:
            return group

        max_ic50 = group["ic50_nm"].max()
        min_ic50 = group["ic50_nm"].min()

        if min_ic50 > 0 and (max_ic50 / min_ic50) > 100:
            return pd.DataFrame()

        consensus_value = group["ic50_nm"].median()

        consensus_entry = group.iloc[0].copy()
        consensus_entry["ic50_nm"] = consensus_value
        return pd.DataFrame([consensus_entry])

    print("Executing multi-assay structural duplicate resolution loops...")
    df_purified_final = df.groupby(
        "InChIKey_Block1", group_keys=False
    ).apply(resolve_multi_assay_duplicates)

    print(f"Final Homogeneous Purified Matrix Size: {df_purified_final.shape[0]} unique compounds.")

    df_purified_final.to_csv(output_path, index=False)
    print(f"Final cleaned dataset exported to '{output_path}'.")
    
if __name__ == "__main__":
    run1_4()