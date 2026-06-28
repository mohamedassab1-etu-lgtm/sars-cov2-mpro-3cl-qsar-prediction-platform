from step_01_remove_salts_hydrates import run2_1
from step_02_enforce_organic_space import run2_2
from step_03_standardize_charges import run2_3
from step_04_unify_tautomers import run2_4
from step_05_generate_identifiers import run2_5

def run():
    print("Starting Chemical Structure Standardization Pipeline...\n\n")
    run2_1()
    print("\n\n")
    run2_2()
    print("\n\n")
    run2_3()
    print("\n\n")
    run2_4()
    print("\n\n")
    run2_5()
    print("\n\nChemical Structure Standardization Pipeline completed successfully.")

if __name__ == "__main__":
    run()