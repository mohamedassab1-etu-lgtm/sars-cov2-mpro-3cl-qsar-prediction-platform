from step_01_extract_raw_data import run1_1
from step_02_apply_quality_filters import run1_2
from step_03_normalize_units_anomalies import run1_3
from step_04_resolve_duplicates import run1_4

def run():
    print("Starting Data Collection & Targeted Data Mining Pipeline...\n\n")
    run1_1()
    print("\n\n")
    run1_2()
    print("\n\n")
    run1_3()
    print("\n\n")
    run1_4()
    print("\n\nData Collection & Targeted Data Mining Pipeline completed successfully.")

if __name__ == "__main__":
    run()