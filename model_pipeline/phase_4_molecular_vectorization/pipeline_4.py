from step_01_extract_fingerprints import run4_1
from step_02_extract_mordred_descriptors import run4_2
from step_03_matrix_consolidation import run4_3

def run():
    print("Starting Molecular Vectorization Pipeline...\n\n")
    run4_1()
    print("\n\n")
    run4_2()
    print("\n\n")
    run4_3()
    print("\n\nMolecular Vectorization Pipeline completed successfully.")

if __name__ == "__main__":
    run()