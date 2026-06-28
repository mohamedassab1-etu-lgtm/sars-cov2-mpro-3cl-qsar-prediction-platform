from step_01_scaffold_splitting import run5_1
from step_02_feature_pruning import run5_2
from step_03_feature_selection import run5_3
from step_04_exploratory_data_analysis import run5_4

def run():
    print("Starting Dataset Engineering Pipeline...\n\n")
    run5_1()
    print("\n\n")
    run5_2()
    print("\n\n")
    run5_3()
    print("\n\n")
    run5_4()
    print("\n\nDataset Engineering Pipeline completed successfully.")

if __name__ == "__main__":
    run()