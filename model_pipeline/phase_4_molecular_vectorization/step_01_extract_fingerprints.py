import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Chem import MACCSkeys
def run4_1():

    input_path = "phase_3_target_labeling/labeled_target_dataset.csv"
    output_path = "phase_4_molecular_vectorization/01_binary_fingerprints.csv"

    print(f"Loading standardized dataset from '{input_path}'...")
    df = pd.read_csv(input_path)

    morgan_fps = []
    maccs_fps = []
    valid_indices = []

    print("Extracting Sparse Binary Fingerprints (Morgan 2048-bit & MACCS 166-bit)...")
    for idx, row in df.iterrows():
        smiles = row["standardized_isomeric_smiles"]
        mol = Chem.MolFromSmiles(smiles)
        
        if mol is not None:
            morgan = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
            morgan_fps.append(list(morgan))
            
            maccs = MACCSkeys.GenMACCSKeys(mol)
            maccs_fps.append(list(maccs))
            
            valid_indices.append(idx)

    df_valid = df.loc[valid_indices].reset_index(drop=True)

    morgan_cols = [f"Morgan_{i}" for i in range(2048)]
    df_morgan = pd.DataFrame(morgan_fps, columns=morgan_cols)

    maccs_cols = [f"MACCS_{i}" for i in range(167)]
    df_maccs = pd.DataFrame(maccs_fps, columns=maccs_cols).drop(columns=["MACCS_0"])

    df_binary = pd.concat([
        df_valid[["standardized_InChIKey_Block1"]], 
        df_morgan, 
        df_maccs
    ], axis=1)

    df_binary.to_csv(output_path, index=False)
    print(f"2048-bit Morgan and 166-bit MACCS arrays saved to '{output_path}'.")
    
if __name__ == "__main__":
    run4_1()