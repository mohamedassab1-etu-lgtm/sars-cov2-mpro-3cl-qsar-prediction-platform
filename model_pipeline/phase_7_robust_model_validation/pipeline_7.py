from step_01_applicabilite_domaine_ad import run7_1
from step_02_metriques_regression_qsar import run7_2
from step_03_y_scrambling_permutation import run7_3
from step_04_interpretation_mecanistique_shap import run7_4

def run():
    print("Starting Robust Model Validation Pipeline...\n\n")
    run7_1()
    print("\n\n")
    run7_2()
    print("\n\n")
    run7_3()
    print("\n\n")
    run7_4()
    print("\n\nRobust Model Validation Pipeline completed successfully.")

if __name__ == "__main__":
    run()