// src/components/sections/PipelineSection.tsx
import { Database, Filter, GitBranch, BarChart2, ShieldCheck, Zap } from 'lucide-react'

const steps = [
  {
    icon: Database,
    number: '01',
    tag: 'ChEMBL API',
    title: 'Data Ingestion',
    description:
      'Targeted extraction from ChEMBL (CHEMBL3927 / CHEMBL4523582) with strict quality filters: Single Protein, Confidence Score ≥ 8, Standard Relation "=". This eliminates off-target noise and uncertain boundary measurements.',
    details: ['Target: SARS-CoV-2 3CLpro', 'IC₅₀ standard relation only', 'High-confidence assays'],
    color: '#0D9488',
  },
  {
    icon: Filter,
    number: '02',
    tag: 'RDKit §2.2',
    title: 'Standardisation Pipeline',
    description:
      'Every SMILES undergoes four sequential operations: (1) parse & validate, (2) largest-fragment extraction to remove salts/solvents, (3) charge neutralisation, (4) canonical tautomer generation. Guarantees one unique vector per chemical entity.',
    details: ['Salt & solvent removal', 'Charge neutralisation', 'Tautomer canonicalisation'],
    color: '#8B5CF6',
  },
  {
    icon: Zap,
    number: '03',
    tag: 'Featurisation §2.3',
    title: 'Feature Engineering',
    description:
      'Dual fingerprint strategy: Morgan/ECFP4 (radius=2, 2048 bits) encodes local atomic environments via a circular hashing algorithm H = hash(IDₐₜₒₘ + Σ IDᵥₒᵢₛᵢₙₛ). MACCS Keys (166 bits) capture global substructure presence. Total: 2,214-bit feature vector.',
    details: ['ECFP4: 2048 bits', 'MACCS: 166 bits', 'Mordred physico-chemical descriptors'],
    color: '#F59E0B',
  },
  {
    icon: BarChart2,
    number: '04',
    tag: 'Classification §2.4',
    title: 'pIC₅₀ Labelling',
    description:
      'Raw IC₅₀ (nM) → pIC₅₀ = −log₁₀(IC₅₀ × 10⁻⁹). This logarithmic transform linearises the scale and reduces outlier influence. Three pharmacological classes: Actif (pIC₅₀ ≥ 7), Intermédiaire (6–7), Inactif (< 6).',
    details: ['pIC₅₀ ≥ 7 → Actif (≤100 nM)', '6 ≤ pIC₅₀ < 7 → Intermédiaire', 'pIC₅₀ < 6 → Inactif'],
    color: '#10B981',
  },
  {
    icon: GitBranch,
    number: '05',
    tag: 'Splitting §3.3',
    title: 'Bemis-Murcko Scaffold Split',
    description:
      'Molecules are grouped by their Bemis-Murcko scaffold (ring systems + linkers, stripped of side chains). Groups — not individual molecules — are assigned to train/val/test sets. This prevents data leakage and forces genuine structural generalisation.',
    details: ['Scaffold grouping prevents leakage', 'Simulates real drug discovery', '80/10/10 group split'],
    color: '#EF4444',
  },
  {
    icon: ShieldCheck,
    number: '06',
    tag: 'Validation §5–6',
    title: 'Evaluation & Interpretability',
    description:
      'Stratified Group K-Fold cross-validation with F1, PR-AUC, and MCC metrics (robust to class imbalance). Y-scrambling test (Z-score > 3) confirms genuine SAR learning. SHAP TreeExplainer attributes each prediction to specific molecular features.',
    details: ['MCC, PR-AUC, F1-Score', 'Y-Scrambling (Z-score)', 'SHAP feature attribution'],
    color: '#0D9488',
  },
]

export function PipelineSection() {
  return (
    <section id="pipeline" className="py-24 border-t border-slate-800">
      <div className="section-container">
        <div className="mb-16">
          <div className="section-tag">Methodology</div>
          <h2 className="section-heading mb-4">The QSAR Pipeline</h2>
          <p className="section-sub">
            A rigorous end-to-end pipeline from raw bioactivity data to interpretable machine
            learning predictions, faithfully reproducing the methodology of our research report.
          </p>
        </div>

        {/* Timeline */}
        <div className="relative">
          {/* Vertical line */}
          <div className="absolute left-8 lg:left-1/2 top-0 bottom-0 w-px bg-gradient-to-b from-teal via-slate-700 to-transparent hidden md:block" />

          <div className="space-y-12">
            {steps.map((step, idx) => {
              const isRight = idx % 2 === 1
              return (
                <div
                  key={step.number}
                  className={`relative flex flex-col md:flex-row gap-8 ${
                    isRight ? 'md:flex-row-reverse' : ''
                  }`}
                >
                  {/* Dot on timeline */}
                  <div className="hidden md:flex absolute left-1/2 -translate-x-1/2 top-6 w-4 h-4 rounded-full border-2 border-navy-800 z-10"
                    style={{ backgroundColor: step.color }} />

                  {/* Content card */}
                  <div className={`md:w-[calc(50%-2rem)] ${isRight ? 'md:ml-8' : 'md:mr-8'}`}>
                    <div className="card group hover:scale-[1.01] transition-transform duration-200">
                      <div className="flex items-start gap-4 mb-4">
                        <div
                          className="p-2.5 rounded-lg flex-shrink-0"
                          style={{ backgroundColor: `${step.color}20`, border: `1px solid ${step.color}40` }}
                        >
                          <step.icon size={20} style={{ color: step.color }} />
                        </div>
                        <div>
                          <span className="text-xs font-mono text-slate-500 uppercase tracking-widest">
                            {step.tag}
                          </span>
                          <h3 className="font-display font-semibold text-lg text-white">
                            {step.title}
                          </h3>
                        </div>
                        <span
                          className="ml-auto font-display font-bold text-4xl opacity-10"
                          style={{ color: step.color }}
                        >
                          {step.number}
                        </span>
                      </div>

                      <p className="text-slate-400 text-sm leading-relaxed mb-4">
                        {step.description}
                      </p>

                      <div className="flex flex-wrap gap-2">
                        {step.details.map((d) => (
                          <span
                            key={d}
                            className="text-xs font-mono px-2 py-0.5 rounded border"
                            style={{
                              color: step.color,
                              borderColor: `${step.color}40`,
                              backgroundColor: `${step.color}10`,
                            }}
                          >
                            {d}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Spacer for opposite side */}
                  <div className="hidden md:block md:w-[calc(50%-2rem)]" />
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}