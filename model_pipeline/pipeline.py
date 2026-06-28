from phase_1_data_collection import pipeline_1 as p1
from phase_2_chemical_structure_standardization_pipeline import pipeline_2 as p2
from phase_3_target_labeling import pipeline_3 as p3
from phase_4_molecular_vectorization import pipeline_4 as p4
from phase_5_dataset_engineering import pipeline_5 as p5
from phase_6_model_training import pipeline_6 as p6
from phase_7_robust_model_validation import pipeline_7 as p7
from phase_8_production_deployment import main

def run():
    print("Starting Model Pipeline...\n\n")
    p1.run()
    p2.run()
    p3.run()
    p4.run()
    p5.run()
    p6.run()
    p7.run()
    print("\n\nModel Pipeline Completed Successfully.\n")
    
    main.run()

if __name__ == "__main__":
    run()