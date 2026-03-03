'use client'

import { useState } from "react"
import { Loader2 } from "lucide-react"
import { apiClient, type PossibilityOrigin, type ApiError } from "@/lib/api"
import { motion, AnimatePresence } from "framer-motion"
import { DossierViewer } from "@/components/DossierViewer"

export default function Home() {
  const [title, setTitle] = useState("")
  const [description, setDescription] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [resultData, setResultData] = useState<any | null>(null)
  const [dossierData, setDossierData] = useState<any | null>(null)
  const [apiError, setApiError] = useState<ApiError | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setApiError(null)
    setResultData(null)
    setDossierData(null)

    try {
      // Hardcoded strictly for demo MVP context matching Founder
      const res = await apiClient.createPossibility({
        title,
        description,
        origin: "HUMAN",
        proposed_by: "550e8400-e29b-41d4-a716-446655440000"
      })
      setResultData(res)

      // Fetch AI Evaluation
      const evalRes = await apiClient.evaluatePossibility({ possibility: res.possibility })
      setDossierData(evalRes)

    } catch (e: any) {
      setApiError({
        status: e.status || 500,
        message: e.message || 'Unknown Backend Failure',
        details: e.details || ''
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8 mt-12 pb-24">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-black tracking-tighter mb-2 text-glow-cyan">DRAFT POSSIBILITY</h1>
        <p className="text-zinc-500 uppercase text-[10px] font-bold tracking-[0.2em]">
          Institutional Engine // Operational Core // Strategic Planning
        </p>
      </motion.div>

      <AnimatePresence>
        {apiError && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="p-4 bg-destructive/10 text-destructive border border-destructive/20 rounded-md text-sm space-y-2"
          >
            <p className="font-bold flex items-center gap-2">
              HTTP {apiError.status} | REJECTED BY DOMAIN
            </p>
            <p>{apiError.message}</p>
            {apiError.details && <pre className="text-[10px] bg-black/40 p-2 mt-2 rounded overflow-x-auto">{apiError.details}</pre>}
          </motion.div>
        )}
      </AnimatePresence>

      <motion.form
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        onSubmit={handleSubmit}
        className="space-y-6 glass-panel p-8 rounded-2xl shadow-2xl relative overflow-hidden"
      >
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-cyan-500/50 via-emerald-500/50 to-cyan-500/50" />

        <div className="space-y-2">
          <label className="text-[10px] font-black uppercase tracking-[0.3em] text-cyan-500/70">Possibility Title</label>
          <input
            required
            type="text"
            placeholder="e.g. Migrate Core Systems"
            value={title}
            onChange={e => setTitle(e.target.value)}
            className="flex h-11 w-full rounded-md border border-white/10 bg-black/40 px-3 py-2 text-sm text-white ring-offset-background placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 transition-all shadow-inner"
          />
        </div>

        <div className="space-y-2">
          <label className="text-[10px] font-black uppercase tracking-[0.3em] text-cyan-500/70">Detailed Description</label>
          <textarea
            required
            rows={4}
            placeholder="Detail the structural change..."
            value={description}
            onChange={e => setDescription(e.target.value)}
            className="flex min-h-[100px] w-full rounded-md border border-white/10 bg-black/40 px-3 py-2 text-sm text-white ring-offset-background placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 transition-all shadow-inner"
          />
        </div>

        <motion.button
          whileHover={{ scale: 1.01, boxShadow: "0 0 20px rgba(34, 211, 238, 0.4)" }}
          whileTap={{ scale: 0.98 }}
          disabled={isLoading}
          type="submit"
          className="w-full inline-flex items-center justify-center rounded-md text-xs font-black tracking-[0.2em] transition-all disabled:pointer-events-none disabled:opacity-50 bg-primary text-primary-foreground h-12 shadow-lg border border-cyan-400/30"
        >
          {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "PROPOSE INSTITUTIONAL DRAFT"}
        </motion.button>
      </motion.form>

      {/* Policy Signals Panel mock for aesthetics */}
      <AnimatePresence>
        {resultData && resultData.policy_signals?.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="p-6 glass-panel rounded-xl shadow-sm space-y-4"
          >
            <h3 className="text-[10px] font-black uppercase tracking-[0.3em] text-emerald-500/70">Governance Signals</h3>
            <div className="space-y-2">
              {resultData.policy_signals.map((s: any, i: number) => (
                <div key={i} className="text-sm bg-muted/40 p-3 rounded-md border border-border/50">
                  <span className="font-bold text-amber-500 mr-2">[{s.level}]</span>
                  {s.message}
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* AI Dossier Render */}
      <AnimatePresence>
        {dossierData && (
          <motion.div
            initial={{ opacity: 0, filter: 'blur(8px)', y: 20 }}
            animate={{ opacity: 1, filter: 'blur(0px)', y: 0 }}
            transition={{ duration: 0.6, ease: "circOut" }}
            className="space-y-8 mt-12 p-10 glass-panel border-2 border-cyan-500/20 rounded-3xl shadow-2xl relative overflow-hidden"
          >
            {/* Decorative high-tech glow */}
            <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-500/10 rounded-full blur-[120px] pointer-events-none -mr-48 -mt-48" />

            <DossierViewer data={dossierData} />

            <div className="mt-8 pt-6 border-t border-white/5 relative z-10">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => {
                  // Redirect to decision page or promote
                  window.location.href = `/decision/${dossierData.decision.id}`
                }}
                className="w-full px-4 py-3 bg-cyan-500 text-black font-black tracking-widest rounded-md shadow-[0_0_20px_rgba(6,182,212,0.4)] hover:bg-cyan-400 transition-colors uppercase italic"
              >
                PROCEED TO INSTITUTIONAL PROMOTE
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
