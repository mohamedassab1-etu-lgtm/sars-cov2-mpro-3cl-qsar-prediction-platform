// src/components/ui/Navbar.tsx
import { useState, useEffect } from 'react'
import { FlaskConical, Menu, X } from 'lucide-react'

const NAV_LINKS = [
  { href: '#pipeline', label: 'Pipeline' },
  { href: '#eda', label: 'EDA' },
  { href: '#predictor', label: 'Predictor' },
  { href: '#interpretability', label: 'SHAP' },
]

export function Navbar() {
  const [scrolled, setScrolled] = useState(false)
  const [open, setOpen] = useState(false)

  useEffect(() => {
    const handler = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handler)
    return () => window.removeEventListener('scroll', handler)
  }, [])

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled ? 'bg-navy/95 backdrop-blur-md border-b border-slate-800' : ''
      }`}
    >
      <div className="section-container">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <a href="#hero" className="flex items-center gap-2 group">
            <div className="p-1.5 rounded-lg bg-teal/10 border border-teal/20 group-hover:bg-teal/20 transition-colors">
              <FlaskConical size={18} className="text-teal" />
            </div>
            <span className="font-display font-bold text-white">
              QSAR<span className="text-teal">-Cov</span>Predict
            </span>
          </a>

          {/* Desktop links */}
          <div className="hidden md:flex items-center gap-1">
            {NAV_LINKS.map((link) => (
              <a
                key={link.href}
                href={link.href}
                className="px-4 py-2 text-sm text-slate-400 hover:text-white hover:bg-slate-800
                           rounded-lg transition-all duration-150 font-medium"
              >
                {link.label}
              </a>
            ))}
            <a
              href="#predictor"
              className="ml-4 btn-primary py-2 px-4 text-sm"
            >
              Run Prediction
            </a>
          </div>

          {/* Mobile menu button */}
          <button
            className="md:hidden p-2 text-slate-400 hover:text-white"
            onClick={() => setOpen(!open)}
          >
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        {/* Mobile menu */}
        {open && (
          <div className="md:hidden pb-4 space-y-1 border-t border-slate-800 pt-3">
            {NAV_LINKS.map((link) => (
              <a
                key={link.href}
                href={link.href}
                className="block px-4 py-3 text-sm text-slate-300 hover:text-white hover:bg-slate-800 rounded-lg"
                onClick={() => setOpen(false)}
              >
                {link.label}
              </a>
            ))}
          </div>
        )}
      </div>
    </nav>
  )
}