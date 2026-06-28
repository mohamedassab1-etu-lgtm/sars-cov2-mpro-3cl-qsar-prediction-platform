import os
import joblib
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem, MACCSkeys
from rdkit.Chem.MolStandardize import rdMolStandardize
from mordred import Calculator, descriptors
from sklearn.metrics import pairwise_distances
from rdkit.Chem import SaltRemover

class QSARPredictor:
    def __init__(self, model_path, train_data_path, scaler_path=None):
        """Initializes the QSAR Predictor, loading the model, scaler, and AD matrices."""
        print("Loading ML components into memory...")
        self.model = joblib.load(model_path)
        
        self.scaler = joblib.load(scaler_path) if scaler_path and os.path.exists(scaler_path) else None
        
        self.salt_remover = SaltRemover.SaltRemover()
        self.fragment_chooser = rdMolStandardize.LargestFragmentChooser()
        self.uncharger = rdMolStandardize.Uncharger()
        self.tautomer_enumerator = rdMolStandardize.TautomerEnumerator()
        self.ALLOWED_ELEMENTS = {'C', 'H', 'O', 'N', 'P', 'S', 'F', 'Cl', 'Br', 'I'}

        self.calc = Calculator(descriptors, ignore_3D=True)
        
        df_train = pd.read_csv(train_data_path)
        metadata_cols = ["standardized_InChIKey_Block1", "standardized_isomeric_smiles", 
                         "ic50_nm", "pIC50", "activity_class", "activity_label"]
        self.expected_features = [c for c in df_train.columns if c not in metadata_cols]
        
        self.bin_cols = [c for c in self.expected_features if "Morgan_" in c or "MACCS_" in c]
        self.X_train_bin = df_train[self.bin_cols].astype(bool).values
        
        train_dist = pairwise_distances(self.X_train_bin, metric='jaccard')
        train_k_dist = np.sort(train_dist, axis=1)[:, 1:6].mean(axis=1)
        
        Z_SCORE = 3.0
        self.D_c = np.mean(train_k_dist) + (Z_SCORE * np.std(train_k_dist))
        print(f"AD Threshold (D_c) adjusted to: {self.D_c:.4f}")

    def standardize(self, smiles):
        """Phase 2: Standardizes the raw SMILES input."""
        mol = Chem.MolFromSmiles(smiles)
        print(mol)
        if not mol: return None
        
        mol = self.salt_remover.StripMol(mol)
        mol = self.fragment_chooser.choose(mol)
        print(mol)
        if not mol: return None

        for atom in mol.GetAtoms():
            if atom.GetSymbol() not in self.ALLOWED_ELEMENTS:
                return None 
        print(mol)
                
        mol = self.uncharger.uncharge(mol)
        print(mol)
        mol = self.tautomer_enumerator.Canonicalize(mol)
        print(mol)
        return Chem.MolToSmiles(mol, isomericSmiles=True) if mol else None

    def vectorize(self, smiles):
        """Phase 4: Converts standardized SMILES into the feature vector."""
        mol = Chem.MolFromSmiles(smiles)
        
        morgan = list(AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048))
        maccs = list(MACCSkeys.GenMACCSKeys(mol))[1:]
        
        bin_dict = {f"Morgan_{i}": val for i, val in enumerate(morgan)}
        bin_dict.update({f"MACCS_{i+1}": val for i, val in enumerate(maccs)})
        
        mordred_res = self.calc(mol)
        cont_dict = {str(k): v for k, v in mordred_res.drop_missing().items()}
        
        combined_features = {**bin_dict, **cont_dict}
        aligned_vector = [combined_features.get(f, 0.0) for f in self.expected_features]
        df_vector = pd.DataFrame([aligned_vector], columns=self.expected_features)
            
        return df_vector.apply(pd.to_numeric, errors='coerce').fillna(0)

    def predict(self, raw_smiles):
        """End-to-End Inference Pipeline."""
        std_smiles = self.standardize(raw_smiles)
        if not std_smiles:
            return {"error": "Invalid SMILES or molecule violates Organic Space boundaries."}

        vector_df = self.vectorize(std_smiles)

        input_bin = vector_df[self.bin_cols].astype(bool).values
        dist = pairwise_distances(input_bin, self.X_train_bin, metric='jaccard')
        k_dist = np.sort(dist, axis=1)[:, 0:5].mean(axis=1)[0]
        
        in_domain = bool(k_dist <= self.D_c)
        confidence = round(1.0 - k_dist, 4) 

        X_input = vector_df.values 
        if self.scaler:
            X_input = self.scaler.transform(X_input)

        pic50 = round(float(self.model.predict(X_input)[0]), 3)

        if not in_domain:
            bio_class = "Unreliable (Out of Domain)"
        elif pic50 >= 6.0:
            bio_class = "Actif"
        else:
            bio_class = "Inactif"

        return {
            "raw_smiles": raw_smiles,
            "standardized_smiles": std_smiles,
            "predicted_pIC50": pic50,
            "bioactivity_class": bio_class,
            "in_applicability_domain": in_domain,
            "ad_distance": round(k_dist, 4),
            "ad_threshold": round(self.D_c, 4),
            "confidence_score": confidence,
            "status": "Success" if in_domain else "Warning: Extrapolation Risk (OOD)"
        }