import sys
import os
import uvicorn
sys.path.append(os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd
from inference import QSARPredictor

app = FastAPI(
    title="SARS-CoV-2 Mpro QSAR Predictor",
    description="REST API for predicting the pIC50 bioactivity of 3CLpro inhibitors.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

predictor = None

class PredictRequest(BaseModel):
    smiles: str
    
class PredictResponse(BaseModel):
    raw_smiles: str
    standardized_smiles: str = None
    predicted_pIC50: float = None
    bioactivity_class: str = None
    in_applicability_domain: bool = None
    ad_distance: float = None
    ad_threshold: float = None
    confidence_score: float = None
    status: str
    error: str = None

@app.on_event("startup")
def load_model():
    """Loads the model, scaler, and matrices into RAM exactly once when the server boots."""
    global predictor
    try:
        MODEL_PATH = "phase_6_model_training/Final_Model/best_qsar_model.pkl"
        TRAIN_DATA_PATH = "phase_5_dataset_engineering/03_train_selected.csv"
        
        SCALER_PATH = "phase_6_model_training/Final_Model/scaler.pkl" 
        
        predictor = QSARPredictor(
            model_path=MODEL_PATH, 
            train_data_path=TRAIN_DATA_PATH,
            scaler_path=SCALER_PATH
        )
        print("[INFO] QSAR Predictor successfully loaded and ready for inference.")
    except Exception as e:
        print(f"[ERROR] Failed to load ML components: {str(e)}")

@app.get("/api/health", tags=["System"])
def health_check():
    """Endpoint to verify the API and ML engine are online."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Machine Learning model is not loaded.")
    return {"status": "Online", "model_loaded": True, "target": "SARS-CoV-2 3CLpro"}

@app.post("/api/predict", response_model=PredictResponse, tags=["Inference"])
def predict_bioactivity(request: PredictRequest):
    """
    Accepts a raw SMILES string, standardizes it, checks the Applicability Domain, 
    and predicts the continuous pIC50 concentration.
    """
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not initialized.")
        
    try:
        result = predictor.predict(request.smiles)
        
        if "error" in result:
            return PredictResponse(
                raw_smiles=request.smiles,
                status="Failed",
                error=result["error"]
            )
            
        return PredictResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference Engine Error: {str(e)}")

@app.get("/api/eda", tags=["EDA"])
def get_eda_data():
    """
    Serves the t-SNE coordinates, SALI activity cliffs, and dataset statistics for the React UI.
    """
    tsne_path = "phase_5_dataset_engineering/EDA_Outputs/04_tsne_coordinates.csv"
    sali_path = "phase_5_dataset_engineering/EDA_Outputs/04_sali_activity_cliffs.csv"

    if not os.path.exists(tsne_path) or not os.path.exists(sali_path):
        raise HTTPException(
            status_code=404, 
            detail="EDA outputs not found. Please run Phase 5 (step_04) to generate the CSVs."
        )

    try:
        df_tsne = pd.read_csv(tsne_path)
        tsne_points = []
        
        total_molecules = len(df_tsne)
        
        labels = df_tsne.get("Activity_Label", df_tsne.get("activity_label", pd.Series())).tolist()
        count_actifs = labels.count("Actif")
        count_intermediaires = labels.count("Intermédiaire") + labels.count("Intermediaire")
        count_inactifs = labels.count("Inactif")

        for _, row in df_tsne.iterrows():
            smiles_val = row.get("SMILES", row.get("standardized_isomeric_smiles", row.get("smiles", "Unknown")))
            label_val = row.get("Activity_Label", row.get("activity_label", "Unknown"))
            
            tsne_points.append({
                "x": float(row.get("TSNE_1", 0)),
                "y": float(row.get("TSNE_2", 0)),
                "label": label_val, 
                "smiles": smiles_val
            })

        df_sali = pd.read_csv(sali_path)
        sali_pairs = []
        for _, row in df_sali.iterrows():
            pic50_i = float(row.get("Molecule_1_pIC50", 0))
            pic50_j = float(row.get("Molecule_2_pIC50", 0))
            
            sali_pairs.append({
                "smiles_i": str(row.get("Molecule_1_ID", "Unknown")), 
                "smiles_j": str(row.get("Molecule_2_ID", "Unknown")),
                "pic50_i": pic50_i,
                "pic50_j": pic50_j,
                "delta_pic50": abs(pic50_i - pic50_j),
                "tanimoto": float(row.get("Tanimoto_Similarity", 0)),
                "sali": float(row.get("SALI_Score", 0))
            })

        dataset_stats = {
            "total": total_molecules,
            "actifs": count_actifs,
            "intermediaires": count_intermediaires,
            "inactifs": count_inactifs,
            "chembl_target": "SARS-CoV-2 3CLpro", 
            "feature_dim": 2214
        }

        return {
            "tsne_points": tsne_points,
            "sali_pairs": sali_pairs,
            "dataset_stats": dataset_stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse EDA data: {str(e)}")

@app.get("/api/shap-plot", tags=["Interpretability"])
def get_shap_plot():
    """
    Serves the static SHAP summary plot image generated by the Phase 7 validation.
    """
    plot_path = "phase_7_robust_model_validation/Resultats/04_shap_summary_plot.png"
    
    if not os.path.exists(plot_path):
        raise HTTPException(
            status_code=404, 
            detail="SHAP plot not found. Ensure Phase 7 (04_interpretation_mecanistique_shap.py) has been executed."
        )
        
    return FileResponse(plot_path, media_type="image/png")

def run():
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
    
if __name__ == "__main__":
    run()