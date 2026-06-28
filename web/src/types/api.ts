export interface PredictResponse {
  raw_smiles: string;
  standardized_smiles: string | null;
  predicted_pIC50: number | null;
  bioactivity_class: ActivityClass | null;
  in_applicability_domain: boolean | null;
  ad_distance: number | null;
  ad_threshold: number | null;
  confidence_score: number | null;
  status: string;
  error: string | null;
}

export type ActivityClass = 'Actif' |'Intermédiaire' | 'Inactif' | 'Unreliable (Out of Domain)'

export interface ApplicabilityDomain {
  in_domain: boolean
  avg_tanimoto: number
  threshold: number
  k_neighbors: number
  warning: string | null
}

export interface PhysicochemDescriptors {
  molecular_weight: number
  logp: number
  tpsa: number
  num_hbd: number
  num_hba: number
  num_rotatable_bonds: number
  num_rings: number
}

export interface SHAPEntry {
  feature: string
  shap_value: number
  direction: 'positive' | 'negative'
}

export interface TSNEPoint {
  x: number
  y: number
  label: ActivityClass
  smiles: string
}

export interface SALIPair {
  smiles_i: string
  smiles_j: string
  tanimoto: number
  delta_pic50: number
  sali: number
}

export interface EDAResponse {
  tsne_points: TSNEPoint[]
  sali_pairs: SALIPair[]
  dataset_stats: {
    total: number
    actifs: number
    intermediaires: number
    inactifs: number
    chembl_target: string
    feature_dim: number
  }
}