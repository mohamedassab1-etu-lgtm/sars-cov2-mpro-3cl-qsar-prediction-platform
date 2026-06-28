// src/lib/api.ts
import type { EDAResponse, PredictResponse } from '@/types/api'

const API_BASE_URL = 'http://localhost:8000/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail ?? `HTTP ${res.status}`)
  }
  return res.json() as Promise<T>
}

export const predictBioactivity = async (smiles: string): Promise<PredictResponse> => {
  try {
    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ smiles }),
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }

    const data: PredictResponse = await response.json();
    return data;
  } catch (error) {
    console.error("Failed to fetch prediction:", error);
    // Return a structured error so the UI doesn't crash
    return {
      raw_smiles: smiles,
      standardized_smiles: null,
      predicted_pIC50: null,
      bioactivity_class: null,
      in_applicability_domain: null,
      ad_distance: null,
      ad_threshold: null,
      confidence_score: null,
      status: "Failed",
      error: "Unable to connect to the Machine Learning server. Is FastAPI running?",
    };
  }
};

/** GET /api/v1/eda — t-SNE + SALI data */
export async function fetchEDA(): Promise<EDAResponse> {
  return request<EDAResponse>('/eda')
}

// export const fetchEDA = async (): Promise<EDAResponse> => {
//   return { tsne_points: [], sali_pairs: [] };
// };

/** GET /api/v1/health */
export async function fetchHealth(): Promise<{ status: string; model_loaded: boolean }> {
  return request('/health')
}