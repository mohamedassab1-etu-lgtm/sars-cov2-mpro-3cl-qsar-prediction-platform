import { useState } from 'react';
import { PredictResponse } from '@/types/api';
import { predictBioactivity } from '@/lib/api';
import { CLASS_BG, CLASS_COLORS } from '@/lib/utils';
import { Loader2, AlertTriangle, XCircle, Beaker } from 'lucide-react';

export const PredictorSection = () => {
  const [smilesInput, setSmilesInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<PredictResponse | null>(null);

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!smilesInput.trim()) return;
    setLoading(true);
    setResult(null);
    const data = await predictBioactivity(smilesInput);
    setResult(data);
    setLoading(false);
  };

  return (
    <section id="predictor" className="py-20 bg-slate-900 relative">
      <div className="max-w-4xl mx-auto px-6 relative z-10">

        <div className="flex flex-col items-center mb-10">
          <Beaker className="text-teal mb-4" size={40} />
          <h2 className="text-4xl font-display font-bold text-white text-center">Criblage QSAR en Direct</h2>
          <p className="text-slate-400 mt-3 text-center max-w-xl">
            Testez de nouvelles molécules contre la protéase 3CLpro du SARS-CoV-2.
          </p>
        </div>

        <div className="bg-slate-800 p-6 rounded-2xl shadow-2xl mb-8 border border-slate-700">
          <form onSubmit={handlePredict} className="flex flex-col md:flex-row gap-4">
            <input
              type="text"
              placeholder="Exemple (SMILES) : CC(=O)Oc1ccccc1C(=O)O"
              className="flex-1 bg-navy text-white border border-slate-600 rounded-xl px-5 py-4 focus:outline-none focus:ring-2 focus:ring-teal font-mono text-sm"
              value={smilesInput}
              onChange={(e) => setSmilesInput(e.target.value)}
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !smilesInput.trim()}
              className="bg-teal hover:bg-teal-light text-white font-bold py-4 px-8 rounded-xl transition-all duration-200 disabled:opacity-50 flex items-center justify-center min-w-[200px]"
            >
              {loading ? <Loader2 className="animate-spin" size={24} /> : 'Prédire l\'Activité'}
            </button>
          </form>
        </div>

        {/* Results Display */}
        {result && (
          <div className="mt-12 bg-slate-800 rounded-2xl border border-slate-700 p-8 shadow-2xl max-w-3xl mx-auto animate-fade-in">

            {/* Error Handling */}
            {result.status === "Failed" || result.error ? (
              <div className="flex items-center gap-4 text-red-400 bg-red-400/10 p-4 rounded-lg border border-red-400/20">
                <XCircle size={28} />
                <p className="font-mono text-sm">{result.error || "Prediction failed. Check SMILES format."}</p>
              </div>
            ) : (
              <div className="space-y-6">

                {/* Out of Domain Warning Banner */}
                {!result.in_applicability_domain && (
                  <div className="flex items-start gap-3 bg-amber-500/10 border border-amber-500/30 p-4 rounded-lg text-amber-400 mb-6">
                    <AlertTriangle className="shrink-0 mt-0.5" size={20} />
                    <div className="text-sm">
                      <p className="font-bold mb-1">Avertissement : Hors du Domaine d'Applicabilité (AD)</p>
                      <p className="opacity-90 leading-relaxed">
                        Cette molécule est trop éloignée de notre espace chimique d'entraînement.
                        La distance Jaccard ({result.ad_distance?.toFixed(3)}) dépasse le seuil critique de sécurité ({result.ad_threshold?.toFixed(3)}).
                        La prédiction ci-dessous est considérée comme <strong>non fiable</strong>.
                      </p>
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Bioactivity Class */}
                  <div className="bg-navy/50 p-6 rounded-xl border border-slate-700 flex flex-col justify-center items-center text-center">
                    <p className="text-sm text-slate-400 mb-3 font-mono">Classification</p>
                      <div className={`px-4 py-2 rounded-lg font-bold ${CLASS_BG[result.bioactivity_class as keyof typeof CLASS_BG] || 'bg-slate-800 text-white'}`}>
                        {result.bioactivity_class}
                      </div>
                    </div>

                    {/* pIC50 Score */}
                    <div className="bg-navy/50 p-6 rounded-xl border border-slate-700 flex flex-col justify-center items-center text-center">
                      <p className="text-sm text-slate-400 mb-2 font-mono">pIC50 Prédit</p>
                      <p className={`text-5xl font-black ${result.in_applicability_domain ? 'text-white' : 'text-slate-600 line-through'}`}>
                        {result.predicted_pIC50 ? result.predicted_pIC50.toFixed(3) : 'N/A'}
                      </p>
                    </div>
                  </div>

                  {/* Technical Details & Confidence */}
                  <div className="bg-navy/30 p-6 rounded-xl border border-slate-700/50">
                    <div className="flex justify-between text-sm text-slate-400 mb-3">
                      <span className="font-semibold">Confiance Statistique (Similarité Tanimoto)</span>
                      <span className="font-mono text-white">{(result.confidence_score! * 100).toFixed(1)}%</span>
                    </div>

                    {/* Progress Bar */}
                    <div className="w-full bg-slate-700 rounded-full h-3 overflow-hidden mb-6">
                      <div
                        className={`h-full rounded-full transition-all duration-1000 ${result.in_applicability_domain ? 'bg-teal' : 'bg-amber-500'}`}
                        style={{ width: `${Math.max(0, result.confidence_score! * 100)}%` }}
                      />
                    </div>

                    {/* SMILES Tracker */}
                    <div className="text-xs font-mono text-slate-500 break-all border-t border-slate-700/50 pt-4 flex flex-col gap-2">
                      <p><span className="text-slate-400">Standardized:</span> {result.standardized_smiles}</p>
                    </div>
                  </div>

                </div>
            )}
              </div>
            )}
          </div>
    </section>
  );
};