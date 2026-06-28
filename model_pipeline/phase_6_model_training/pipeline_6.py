from step_01_lazy_screening import run6_1
from step_02_hyperparameter_tuning import run6_2
from step_03_final_model_training import run6_3

def run():
    print("Starting Model Training Pipeline...\n\n")
    run6_1()
    print("\n\n")
    run6_2()
    print("\n\n")
    run6_3()
    print("\n\nModel Training Pipeline completed successfully.")

if __name__ == "__main__":
    run()