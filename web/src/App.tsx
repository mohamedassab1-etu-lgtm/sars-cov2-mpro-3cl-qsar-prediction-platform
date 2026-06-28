// src/App.tsx
import { Navbar } from '@/components/ui/Navbar'
import { Footer } from '@/components/ui/Footer'
import { HeroSection } from '@/components/sections/HeroSection'
import { PipelineSection } from '@/components/sections/PipelineSection'
import { EDASection } from '@/components/sections/EDASection'
import { PredictorSection } from '@/components/sections/PredictorSection'
import { InterpretabilitySection } from '@/components/sections/InterpretabilitySection'

export default function App() {
  return (
    <div className="min-h-screen bg-navy text-slate-100">
      <Navbar />
      <main className="pt-16">
        <HeroSection />
        <PipelineSection />
        <EDASection />
        <PredictorSection />
        <InterpretabilitySection />
      </main>
      <Footer />
    </div>
  )
}