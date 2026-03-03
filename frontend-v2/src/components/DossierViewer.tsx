import {
    AlertTriangle,
    Clock,
    Briefcase,
    User as UserIcon,
    ShieldAlert
} from "lucide-react"
import type { DecisionResponse } from "@/lib/api"
import { motion } from "framer-motion"

export function DossierViewer({ data }: { data: DecisionResponse }) {
    const { decision, dossier } = data

    const renderEmptyTab = (label: string) => (
        <div className="p-8 text-center text-[10px] font-black uppercase tracking-[0.2em] text-zinc-600 bg-zinc-900/20 border border-dashed border-white/5 rounded-xl text-glow-zinc">
            [ NO {label} DATA ATTACHED ]
        </div>
    )

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex flex-col gap-10"
        >
            {/* INSTITUTIONAL HEADER */}
            <motion.div
                initial={{ x: -20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                transition={{ duration: 0.8, ease: "circOut" }}
                className="flex flex-col gap-1 border-b border-white/5 pb-6"
            >
                <h2 className="text-2xl font-black uppercase tracking-tighter italic text-white flex items-center gap-3">
                    <AlertTriangle className="w-6 h-6 text-amber-500 pulse-institutional" />
                    ADVERSARIAL DOSSIER
                </h2>
                <p className="text-[10px] font-bold text-zinc-500 uppercase tracking-[0.3em]">
                    Institutional Deliberation // Multi-Agent Logic Verification
                </p>
            </motion.div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
                {/* LEFT COLUMN: Posture & Synthesis */}
                <div className="space-y-10">
                    {/* SYNTHESIS SUMMARY */}
                    {dossier && (
                        <motion.section
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.3 }}
                            className="space-y-4"
                        >
                            <h3 className="text-[11px] font-black uppercase tracking-[0.2em] text-zinc-400 border-b border-white/5 pb-2">
                                Synthesis Summary
                            </h3>
                            <p className="text-sm text-zinc-300 leading-relaxed font-medium">
                                {dossier.synthesis_summary}
                            </p>
                        </motion.section>
                    )}

                    {/* EXPLICIT TRADEOFFS */}
                    {dossier?.tradeoffs_explicit?.length ? (
                        <motion.section
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.4 }}
                            className="space-y-4"
                        >
                            <h3 className="text-[11px] font-black uppercase tracking-[0.2em] text-cyan-400/80 border-b border-white/5 pb-2">
                                Explicit Tradeoffs
                            </h3>
                            <ul className="space-y-3">
                                {dossier.tradeoffs_explicit?.map((tradeoff, idx) => (
                                    <li key={idx} className="flex gap-3 text-sm text-zinc-400">
                                        <span className="text-cyan-500 font-bold">•</span>
                                        {tradeoff}
                                    </li>
                                ))}
                            </ul>
                        </motion.section>
                    ) : null}

                    {/* INSTITUTIONAL POSTURE */}
                    {dossier && (
                        <motion.section
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.5 }}
                            className="space-y-4"
                        >
                            <h3 className="text-[11px] font-black uppercase tracking-[0.2em] text-zinc-400 border-b border-white/5 pb-2">
                                Institutional Posture
                            </h3>
                            <div className="glass-panel-accent rounded-xl p-6 space-y-4 shadow-inner">
                                <div className="flex items-center gap-3">
                                    <ShieldAlert className={`w-5 h-5 pulse-institutional ${dossier.decision_posture === 'BLOCKED' ? 'text-rose-500' : 'text-amber-500'}`} />
                                    <span className="font-black uppercase tracking-widest text-xs text-white">
                                        {dossier.decision_posture}
                                    </span>
                                </div>

                                {dossier.blocking_reason && (
                                    <p className="text-rose-400 text-xs font-bold leading-relaxed px-1">
                                        {dossier.blocking_reason}
                                    </p>
                                )}

                                <div className="text-[10px] uppercase tracking-widest text-zinc-500 font-bold pt-2 border-t border-white/5">
                                    Next Required Action:
                                    <span className="ml-2 text-zinc-300">
                                        {dossier.next_required_action}
                                    </span>
                                </div>
                            </div>
                        </motion.section>
                    )}
                </div>

                {/* RIGHT COLUMN: Evaluations */}
                <div className="space-y-10">
                    <section className="space-y-4">
                        <h3 className="text-[11px] font-black uppercase tracking-[0.2em] text-zinc-400 border-b border-white/5 pb-2">
                            Agent Evaluations
                        </h3>

                        {dossier?.agent_evaluations?.length ? (
                            <div className="space-y-4">
                                {dossier.agent_evaluations?.map((agent, idx) => (
                                    <motion.div
                                        key={idx}
                                        initial={{ opacity: 0, x: 20 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: 0.6 + (idx * 0.1) }}
                                        className="group glass-panel-accent rounded-xl p-5 hover:bg-zinc-900/60 transition-all duration-500 hover:scale-[1.01]"
                                    >
                                        <div className="flex justify-between items-center mb-3">
                                            <span className="text-sm font-black uppercase tracking-widest text-white group-hover:text-cyan-400 transition-colors">
                                                {agent.agent_role}
                                            </span>
                                            <div className="flex items-center gap-3">
                                                <div className="w-32 h-1 bg-zinc-800/50 rounded-full overflow-hidden">
                                                    <motion.div
                                                        initial={{ width: 0 }}
                                                        animate={{ width: `${agent.score}%` }}
                                                        transition={{ duration: 1.5, delay: 1, ease: "circOut" }}
                                                        className="h-full bg-cyan-500 shadow-[0_0_15px_rgba(34,211,238,0.6)]"
                                                    />
                                                </div>
                                                <span className="font-mono text-xs font-bold text-cyan-500 text-glow-cyan">
                                                    {agent.score}/100
                                                </span>
                                            </div>
                                        </div>
                                        <p className="text-xs text-zinc-400 leading-relaxed italic border-l-2 border-cyan-500/20 pl-4 py-1">
                                            "{agent.technical_justification}"
                                        </p>
                                        <div className="flex gap-6 mt-4 pt-3 border-t border-white/5">
                                            <div className="flex flex-col">
                                                <span className="text-[8px] font-bold text-zinc-600 uppercase tracking-widest">Risk Exp.</span>
                                                <span className="text-xs font-mono text-zinc-400">{agent.risk_exposure_score}</span>
                                            </div>
                                            <div className="flex flex-col">
                                                <span className="text-[8px] font-bold text-zinc-600 uppercase tracking-widest">Confidence</span>
                                                <span className="text-xs font-mono text-zinc-400">{(agent.confidence_level * 100).toFixed(0)}%</span>
                                            </div>
                                        </div>
                                    </motion.div>
                                ))}
                            </div>
                        ) : (
                            renderEmptyTab("Agent Evaluations")
                        )}
                    </section>
                </div>
            </div>

            {/* CONTEXT FOOTER */}
            <motion.footer
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 1 }}
                className="mt-8 pt-6 border-t border-white/5 grid grid-cols-2 md:grid-cols-4 gap-6"
            >
                <div className="flex flex-col">
                    <span className="text-[9px] font-bold text-zinc-600 uppercase tracking-[0.2em]">Context Title</span>
                    <span className="text-xs text-zinc-400 font-medium truncate">{decision.title}</span>
                </div>
                <div className="flex flex-col">
                    <span className="text-[9px] font-bold text-zinc-600 uppercase tracking-[0.2em]">Domain Level</span>
                    <span className="text-xs text-zinc-400 font-mono">{decision.level}</span>
                </div>
                <div className="flex flex-col">
                    <span className="text-[9px] font-bold text-zinc-600 uppercase tracking-[0.2em]">Current Status</span>
                    <span className="text-xs text-emerald-500 font-black tracking-widest uppercase">{decision.status}</span>
                </div>
                <div className="flex flex-col">
                    <span className="text-[9px] font-bold text-zinc-600 uppercase tracking-[0.2em]">Decisor Identity</span>
                    <span className="text-[10px] font-mono text-zinc-500">{decision.decisor_id?.substring(0, 16)}...</span>
                </div>
            </motion.footer>
        </motion.div>
    )
}
