import pandas as pd
from rdkit import Chem
from mordred import Calculator, descriptors
def run4_2():

    input_path = "phase_3_target_labeling/labeled_target_dataset.csv"
    output_path = "phase_4_molecular_vectorization/02_continuous_descriptors.csv"

    print(f"Loading standardized dataset from '{input_path}'...")
    df = pd.read_csv(input_path)

    print("Parsing molecules for descriptor calculation...")
    mols = [Chem.MolFromSmiles(smiles) for smiles in df["standardized_isomeric_smiles"]]

    print("Initializing Mordred 2D Descriptor Engine...")
    calc = Calculator(descriptors, ignore_3D=True)

    print("Calculating tabular continuous descriptors (this may take a few minutes)...")
    df_mordred = calc.pandas(mols, quiet=False)

    df_mordred.insert(0, "standardized_InChIKey_Block1", df["standardized_InChIKey_Block1"].values)

    df_mordred.to_csv(output_path, index=False)
    print(f"Continuous Mordred descriptors saved to '{output_path}'.")
    
if __name__ == "__main__":
    run4_2()