// src/components/sections/EDASection.tsx
import { useEffect, useState } from 'react'
import Plot from 'react-plotly.js'
import { fetchEDA } from '@/lib/api'
import type { EDAResponse } from '@/types/api'
import { CLASS_COLORS } from '@/lib/utils'
import { BarChart2, Loader2, AlertCircle } from 'lucide-react'

function StatBadge({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className="metric-card">
      <span className="text-xs font-mono text-slate-500 uppercase tracking-wider">{label}</span>
      <span className="font-display font-bold text-2xl" style={{ color }}>{value}</span>
    </div>
  )
}

export function EDASection() {
  const [data, setData] = useState<EDAResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchEDA()
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  // ── t-SNE Plotly traces ──────────────────────────────────────────────────
  const tsneTraces = data
    ? (['Actif', 'Intermédiaire', 'Inactif'] as const).map((cls) => {
      const pts = data.tsne_points.filter((p) => p.label === cls)
      return {
        type: 'scatter' as const,
        mode: 'markers' as const,
        name: cls,
        x: pts.map((p) => p.x),
        y: pts.map((p) => p.y),
        text: pts.map((p) => p.smiles),
        hovertemplate: `<b>${cls}</b><br>SMILES: %{text}<extra></extra>`,
        marker: {
          color: CLASS_COLORS[cls],
          size: 10,
          opacity: 0.85,
          line: { color: '#0F172A', width: 1 },
        },
      }
    })
    : []

  // ── SALI heatmap / bubble chart ──────────────────────────────────────────
  const saliTrace = data
    ? {
      type: 'scatter' as const,
      mode: 'markers' as const,
      name: 'Activity Cliff',
      x: data.sali_pairs.map((p) => p.tanimoto),    // Numerical X-axis
      y: data.sali_pairs.map((p) => p.delta_pic50), // Numerical Y-axis
      text: data.sali_pairs.map(
        (p) => `M1: ${p.smiles_i}<br>M2: ${p.smiles_j}<br>Tc: ${p.tanimoto.toFixed(3)}<br>ΔpIC₅₀: ${p.delta_pic50.toFixed(2)}<br>SALI: ${p.sali.toFixed(2)}`
      ),
      hovertemplate: '%{text}<extra></extra>',
      marker: {
        color: data.sali_pairs.map((p) => p.sali),
        colorscale: [
          [0, '#1E293B'],   // slate-800
          [0.5, '#0D9488'], // teal
          [1, '#EF4444'],   // red-500
        ] as any,
        showscale: true,
        colorbar: {
          title: { text: 'SALI' }, // Enveloppé dans un objet text pour satisfaire TypeScript
          titlefont: { color: '#94A3B8' },
          tickfont: { color: '#94A3B8' },
          bgcolor: 'transparent',
          bordercolor: '#334155',
        },
        // Kept the new safe sizing logic to prevent massive bubbles
        size: data.sali_pairs.map((p) => Math.min(Math.max(p.sali * 1.5, 6), 35)),
        opacity: 0.8,
        line: { color: '#0F172A', width: 0.5 },
      },
    }
    : null;

  const plotLayout = {
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'rgba(15,23,42,0.6)',
    font: { family: 'Inter, sans-serif', color: '#94A3B8', size: 12 },
    margin: { l: 50, r: 20, t: 20, b: 50 },
    legend: {
      bgcolor: 'rgba(30,41,59,0.8)',
      bordercolor: '#334155',
      borderwidth: 1,
      font: { color: '#CBD5E1' },
    },
    xaxis: {
      gridcolor: '#1E293B',
      zerolinecolor: '#334155',
      tickfont: { color: '#64748B' },
    },
    yaxis: {
      gridcolor: '#1E293B',
      zerolinecolor: '#334155',
      tickfont: { color: '#64748B' },
    },
  }

  return (
    <section id="eda" className="py-24 border-t border-slate-800 bg-navy-800/30">
      <div className="section-container">
        <div className="mb-12">
          <div className="section-tag">
            <BarChart2 size={12} />
            Exploratory Data Analysis
          </div>
          <h2 className="section-heading mb-4">Chemical Space Analysis</h2>
          <p className="section-sub">
            t-SNE projection of molecular fingerprints into 2-D chemical space and
            Structure-Activity Landscape Index (SALI) analysis revealing activity cliffs.
          </p>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-32 gap-3 text-slate-400">
            <Loader2 className="animate-spin text-teal" size={24} />
            <span className="font-mono text-sm">Computing EDA embeddings…</span>
          </div>
        )}

        {error && (
          <div className="flex items-center gap-3 p-6 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400">
            <AlertCircle size={20} />
            <p className="font-mono text-sm">
              API error: {error}. Ensure the FastAPI server is running at{' '}
              <code className="bg-red-500/20 px-1 rounded">http://localhost:8000</code>
            </p>
          </div>
        )}

        {data && (
          <>
            {/* Stats row */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-10">
              <StatBadge label="Total Molecules" value={data.dataset_stats.total} color="#94A3B8" />
              <StatBadge label="Actifs" value={data.dataset_stats.actifs} color="#10B981" />
              <StatBadge label="Intermédiaires" value={data.dataset_stats.intermediaires} color="#FBBF24" />
              <StatBadge label="Inactifs" value={data.dataset_stats.inactifs} color="#EF4444" />
            </div>

            {/* Charts grid */}
            <div className="grid lg:grid-cols-2 gap-6">
              {/* t-SNE */}
              <div className="card">
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-display font-semibold text-white">
                    Chemical Space — t-SNE
                  </h3>
                  <span className="text-xs font-mono text-teal bg-teal/10 px-2 py-0.5 rounded border border-teal/20">
                    §3.2
                  </span>
                </div>
                <p className="text-xs text-slate-500 mb-4">
                  2-D projection of ECFP4 + MACCS fingerprints. Proximity = structural similarity.
                </p>
                <Plot
                  data={tsneTraces}
                  layout={{
                    ...plotLayout,
                    xaxis: { ...plotLayout.xaxis, title: { text: 't-SNE Dimension 1' } },
                    yaxis: { ...plotLayout.yaxis, title: { text: 't-SNE Dimension 2' } },
                    height: 380,
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              </div>

              {/* SALI */}
              <div className="card">
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-display font-semibold text-white">
                    Activity Landscape — SALI
                  </h3>
                  <span className="text-xs font-mono text-teal bg-teal/10 px-2 py-0.5 rounded border border-teal/20">
                    §3.2
                  </span>
                </div>
                <p className="text-xs text-slate-500 mb-4">
                  SALI = |ΔpIC₅₀| / (1 − Tc). High SALI = activity cliff (red).
                </p>
                <Plot
                  data={saliTrace ? [saliTrace] : []}
                  layout={{
                    ...plotLayout,
                    xaxis: { ...plotLayout.xaxis, title: { text: 'Tanimoto Similarity (Tc)' } },
                    yaxis: { ...plotLayout.yaxis, title: { text: 'ΔpIC₅₀' } },
                    height: 380,
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              </div>
            </div>

            {/* Top SALI pairs table */}
            <div className="mt-6 card">
              <h3 className="font-display font-semibold text-white mb-1">
                Top Activity Cliffs
              </h3>
              <p className="text-xs text-slate-500 mb-4">
                Molecule pairs with high structural similarity but radically different activity.
              </p>
              <div className="overflow-x-auto">
                <table className="w-full text-xs font-mono">
                  <thead>
                    <tr className="border-b border-slate-700 text-slate-500">
                      <th className="text-left py-2 pr-4">Rank</th>
                      <th className="text-left py-2 pr-4">Tanimoto Tc</th>
                      <th className="text-left py-2 pr-4">ΔpIC₅₀</th>
                      <th className="text-left py-2">SALI Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.sali_pairs.slice(0, 8).map((pair, i) => (
                      <tr key={i} className="border-b border-slate-800 hover:bg-slate-800/40">
                        <td className="py-2 pr-4 text-slate-500">{i + 1}</td>
                        <td className="py-2 pr-4 text-slate-300">{pair.tanimoto.toFixed(3)}</td>
                        <td className="py-2 pr-4 text-slate-300">{pair.delta_pic50.toFixed(2)}</td>
                        <td
                          className="py-2 font-bold"
                          style={{ color: pair.sali > 5 ? '#EF4444' : pair.sali > 2 ? '#FBBF24' : '#94A3B8' }}
                        >
                          {pair.sali.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </div>
    </section>
  )
}