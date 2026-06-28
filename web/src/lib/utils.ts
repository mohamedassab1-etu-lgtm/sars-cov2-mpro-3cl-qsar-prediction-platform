// src/lib/utils.ts
import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'
import type { ActivityClass } from '@/types/api'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export const CLASS_COLORS: Record<ActivityClass, string> = {
  Actif: '#10B981',
  'Intermédiaire': '#F59E0B',
  Inactif: '#EF4444',
  'Unreliable (Out of Domain)': '#64748B', // Neutral slate for rejected molecules
}

export const CLASS_BG: Record<ActivityClass, string> = {
  'Actif': 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400',
  'Intermédiaire': 'bg-amber-500/10 border-amber-500/30 text-amber-400',
  'Inactif': 'bg-red-500/10 border-red-500/30 text-red-400',
  'Unreliable (Out of Domain)': 'bg-slate-800 border-slate-600 text-slate-400',
}

export const EXAMPLE_SMILES: Array<{ name: string; smiles: string; expected: ActivityClass }> = [
  {
    name: 'Nirmatrelvir (Paxlovid)',
    smiles: 'CC1(C2CC(=O)N2[C@@H](CC2CCCCC2)C(=O)NC(CC#N)C(=O)N1)C(F)(F)F',
    expected: 'Actif',
  },
  {
    name: 'GC376 analogue',
    smiles: 'O=C(N[C@@H]1CCCN1C(=O)[C@@H](CC1CCCCC1)NC(=O)c1cncc2ccccc12)C1CC1',
    expected: 'Actif',
  },
  {
    name: 'Intermediate inhibitor',
    smiles: 'Cc1ccc(-c2cc(C(F)(F)F)ccc2Oc2ccc(NC(=O)c3ccccc3)cc2)cc1',
    expected: 'Intermédiaire',
  },
  {
    name: 'Aspirin (negative control)',
    smiles: 'CC(=O)Oc1ccccc1C(=O)O',
    expected: 'Inactif',
  },
]