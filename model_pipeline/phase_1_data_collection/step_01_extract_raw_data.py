import pandas as pd

def run1_1():

    input_path = "phase_1_data_collection/CHEMBL4523582_IC50.csv"
    output_path = "phase_1_data_collection/01_raw_bioactivity_data.csv"

    print(f"Loading manual ChEMBL web download from '{input_path}'...")

    raw_df = pd.read_csv(input_path, sep=";")

    column_mapping = {
        'Molecule ChEMBL ID': 'molecule_chembl_id',
        'Smiles': 'canonical_smiles',
        'Standard Type': 'standard_type',
        'Standard Relation': 'standard_relation',
        'Standard Value': 'standard_value',
        'Standard Units': 'standard_units',
        'Target Type': 'target_type',
        'Data Validity Comment': 'data_validity_comment'
    }

    df_mapped = raw_df.rename(columns=column_mapping)

    selected_columns = [
            "molecule_chembl_id",
            "canonical_smiles",
            "standard_type",
            "standard_relation",
            "standard_value",
            "standard_units",
            "target_type",
            "data_validity_comment",
        ]

    df_final = df_mapped[selected_columns]

    print(f"Successfully adapted {df_final.shape[0]} rows.")
    df_final.to_csv(output_path, index=False)
    print(f"File saved as '{output_path}'.")
    
if __name__ == "__main__":
    run1_1()