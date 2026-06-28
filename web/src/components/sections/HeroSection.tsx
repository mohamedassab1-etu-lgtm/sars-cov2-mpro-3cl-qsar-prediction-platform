// src/components/sections/HeroSection.tsx
import { Activity, Dna, FlaskConical, Microscope } from 'lucide-react'

const stats = [
  { label: 'Target', value: '3CLpro', sub: 'SARS-CoV-2 Main Protease' },
  { label: 'ChEMBL ID', value: 'CHEMBL4523582', sub: 'Replicase polyprotein 1ab' },
  { label: 'Feature Space', value: '350 Features', sub: 'ECFP4 + MACCS + Mordred' },
  { label: 'Validation', value: 'Bemis-Murcko', sub: 'Scaffold Split' },
]

export function HeroSection() {
  return (
    <section id="hero" className="relative min-h-screen flex items-center overflow-hidden">
      {/* Background grid */}
      <div
        className="absolute inset-0 opacity-[0.04]"
        style={{
          backgroundImage: `
            linear-gradient(rgba(13,148,136,0.8) 1px, transparent 1px),
            linear-gradient(90deg, rgba(13,148,136,0.8) 1px, transparent 1px)
          `,
          backgroundSize: '60px 60px',
        }}
      />

      {/* Radial glow */}
      <div className="absolute top-1/3 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-teal/10 rounded-full blur-3xl pointer-events-none" />

      <div className="section-container relative z-10 py-24 lg:py-32">
        <div className="max-w-4xl">
          {/* Eyebrow */}
          <div className="section-tag">
            <FlaskConical size={12} />
            Master's Research · Cheminformatics & AI
          </div>

          {/* Title */}
          <h1 className="font-display font-bold text-5xl lg:text-7xl text-white leading-[1.05] mb-6">
            QSAR
            <span className="text-teal">-</span>
            Cov
            <span className="block text-teal">Predict</span>
          </h1>

          <p className="text-xl lg:text-2xl text-slate-300 font-light leading-relaxed mb-4 max-w-3xl">
            AI-driven virtual screening for{' '}
            <span className="text-white font-medium">SARS-CoV-2 3CLpro inhibitors</span>{' '}
            using Quantitative Structure-Activity Relationship modelling.
          </p>

          <p className="text-slate-400 text-base leading-relaxed mb-10 max-w-2xl">
            From ChEMBL bioactivity data to LightGBM predictions — a complete end-to-end
            pipeline integrating RDKit standardisation, Bemis-Murcko scaffold splitting,
            hybrid descriptor vectorization (Fingerprints + Mordred), advanced RFECV feature
            selection, Jaccard Applicability Domain validation, and SHAP interpretability.
          </p>

          {/* CTAs */}
          <div className="flex flex-wrap gap-4 mb-20">
            <a href="#predictor" className="btn-primary text-base">
              <Activity size={18} />
              Run Prediction
            </a>
            <a
              href="#pipeline"
              className="inline-flex items-center gap-2 px-6 py-3 border border-slate-600
                         text-slate-300 rounded-lg hover:border-teal/50 hover:text-white
                         transition-all duration-200 font-medium text-base"
            >
              <Dna size={18} />
              Explore Pipeline
            </a>
          </div>

          {/* Stats grid */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {stats.map((s) => (
              <div key={s.label} className="card p-4">
                <p className="text-xs font-mono text-teal uppercase tracking-wider mb-1">
                  {s.label}
                </p>
                <p className="font-display font-semibold text-lg text-white leading-tight">
                  {s.value}
                </p>
                <p className="text-xs text-slate-500 mt-0.5">{s.sub}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Floating icons — decorative */}
        <div className="hidden lg:block absolute right-0 top-1/2 -translate-y-1/2">
          <div className="relative w-80 h-80 opacity-20">
            {[Microscope, Dna, FlaskConical, Activity].map((Icon, i) => (
              <div
                key={i}
                className="absolute"
                style={{
                  top: `${[10, 55, 5, 60][i]}%`,
                  left: `${[15, 65, 70, 10][i]}%`,
                  transform: `scale(${[1.8, 1.4, 1.6, 2][i]})`,
                }}
              >
                <Icon className="text-teal" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}