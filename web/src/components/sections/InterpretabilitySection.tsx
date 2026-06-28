import { Brain } from 'lucide-react'

export function InterpretabilitySection() {
  return (
    <section id="interpretability" className="py-16 bg-navy">
      <div className="max-w-5xl mx-auto px-6">
        <div className="flex items-center gap-3 mb-8">
          <Brain className="text-teal" size={28} />
          <h2 className="text-3xl font-display font-bold text-white">Interprétation Mécanistique (SHAP)</h2>
        </div>

        <div className="bg-slate-800 rounded-xl p-8 border border-slate-700 shadow-xl">
          <p className="text-slate-300 mb-6 leading-relaxed">
            Conformément au <strong>Principe 5 de l'OCDE</strong> (Transparence et Explicabilité), notre modèle XGBoost a été interprété à l'aide des valeurs SHAP (Shapley Additive exPlanations). Le graphique ci-dessous, généré lors de la phase de validation de notre pipeline (Phase 7), démontre l'impact de chaque empreinte moléculaire sur le score final pIC50.
          </p>

          <div className="bg-slate-900 rounded-lg p-8 flex flex-col items-center justify-center border border-slate-700 min-h-[300px]">
            <img
              src="/api/shap-plot"
              alt="SHAP Summary Plot"
              className="max-w-full h-auto rounded shadow-lg"
              onError={(e) => {
                e.currentTarget.style.display = 'none';
                console.log("Error: ", e)
                // Optionally handle error state here
              }}
            />
          </div>
        </div>
      </div>
    </section>
  )
}