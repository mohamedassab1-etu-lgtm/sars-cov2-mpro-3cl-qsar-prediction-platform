// src/components/ui/Footer.tsx
import { FlaskConical, Github } from 'lucide-react'

export function Footer() {
  return (
    <footer className="border-t border-slate-800 py-12">
      <div className="section-container">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center gap-2">
            <FlaskConical size={18} className="text-teal" />
            <span className="font-display font-semibold text-white">QSAR-CovPredict</span>
          </div>

          <div className="text-center">
            <p className="text-xs font-mono text-slate-500">
              Master's Research · Modélisation QSAR pour la découverte d'inhibiteurs du SRAS-CoV-2
            </p>
            <p className="text-xs text-slate-600 mt-1">
              RDKit · LightGBM · SHAP · ChEMBL3927 · Bemis-Murcko Scaffold Splitting
            </p>
          </div>

          <div className="flex gap-3 text-xs font-mono text-slate-500">
            <span className="text-teal">§2.2</span> RDKit
            <span className="text-teal">§3.3</span> Scaffold
            <span className="text-teal">§6.1</span> AD
            <span className="text-teal">§6.2</span> SHAP
          </div>
        </div>
      </div>
    </footer>
  )
}