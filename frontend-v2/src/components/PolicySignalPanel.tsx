'use client'

import type { PolicySignal } from "@/lib/api"
import { AlertCircle, CheckCircle2, Info } from "lucide-react"
import { motion } from "framer-motion"

export function PolicySignalPanel({ signals }: { signals: PolicySignal[] | undefined }) {
    if (!signals || signals.length === 0) {
        return (
            <div className="border border-dashed border-white/5 p-6 rounded-xl text-[10px] font-bold uppercase tracking-widest text-zinc-600 bg-zinc-900/20 text-center italic">
                [ NO ACTIVE POLICY SIGNALS DETECTED ]
            </div>
        )
    }

    const getSeverityStyles = (level: string) => {
        switch (level) {
            case 'WARNING_RED':
                return "border-rose-500 text-rose-500 bg-rose-500/10 shadow-[0_0_20px_rgba(244,63,94,0.1)]"
            case 'WARNING_YELLOW':
                return "border-amber-500/50 text-amber-500 bg-amber-500/10 shadow-[0_0_20px_rgba(245,158,11,0.05)]"
            case 'INFO_GREEN':
                return "border-emerald-500/50 text-emerald-500 bg-emerald-500/10 shadow-[0_0_20px_rgba(16,185,129,0.05)]"
            default:
                return "border-white/10 glass-panel-accent text-white"
        }
    }

    const getIcon = (level: string) => {
        switch (level) {
            case 'WARNING_RED': return <AlertCircle className="w-5 h-5 text-rose-500 shrink-0 mt-0.5 pulse-institutional" />
            case 'WARNING_YELLOW': return <AlertCircle className="w-5 h-5 text-amber-500 shrink-0 mt-0.5 pulse-institutional" />
            case 'INFO_GREEN': return <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
            default: return <Info className="w-5 h-5 text-zinc-500 shrink-0 mt-0.5" />
        }
    }

    return (
        <div className="space-y-6">
            <h3 className="text-[10px] font-black tracking-[0.3em] uppercase text-zinc-500 mb-6 border-b border-white/5 pb-2">
                Active Governance Signals
            </h3>
            <div className="flex flex-col gap-4">
                {signals.map((signal, idx) => (
                    <motion.div
                        key={`${signal.policy_name}-${idx}`}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: idx * 0.15, duration: 0.6 }}
                        className={`flex items-start gap-4 p-6 py-5 border rounded-xl transition-all duration-500 ${getSeverityStyles(signal.level)}`}
                    >
                        {getIcon(signal.level)}
                        <div className="space-y-3 w-full">
                            <div className="flex items-center gap-3">
                                <span className="font-mono text-xs font-black uppercase tracking-[0.2em]">{signal.policy_name}</span>
                                <span className="text-[9px] font-black opacity-80 border border-current/30 px-2 py-0.5 rounded-sm uppercase tracking-widest">
                                    {signal.level.replace('WARNING_', '')}
                                </span>
                            </div>
                            <p className="text-sm font-medium leading-relaxed opacity-90 text-zinc-300">
                                {signal.message}
                            </p>
                            {/* Raw Context Render for Institutional Mirroring */}
                            {signal.context && Object.keys(signal.context).length > 0 && (
                                <pre className="mt-4 text-[9px] font-mono font-medium opacity-60 bg-black/40 p-4 rounded-lg overflow-x-auto border border-white/5 scrollbar-hide">
                                    {JSON.stringify(signal.context, null, 2)}
                                </pre>
                            )}
                        </div>
                    </motion.div>
                ))}
            </div>
        </div>
    )
}
