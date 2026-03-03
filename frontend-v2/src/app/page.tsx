'use client'

import { useQuery } from "@tanstack/react-query"
import { apiClient } from "@/lib/api"
import { DecisionCard } from "@/components/DecisionCard"
import type { DecisionResponse } from "@/lib/api"
import { motion } from "framer-motion"

export default function Home() {
    const { data: decisions = [], isLoading, error } = useQuery({
        queryKey: ['decisions'],
        queryFn: () => apiClient.getDecisions(),
        refetchInterval: 5000 // Institutional heartbeat
    })

    const renderGroup = (title: string, items: DecisionResponse[], index: number) => (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 + (index * 0.1) }}
            className="space-y-4"
        >
            <div className="flex items-center justify-between border-b border-border/50 pb-2">
                <h2 className="text-xl font-black tracking-tight uppercase text-foreground/90">{title}</h2>
                <span className="text-[10px] text-zinc-500 font-bold tracking-[0.2em] bg-zinc-900 border border-white/5 px-2 py-0.5 rounded-sm">{items.length} ITEMS</span>
            </div>

            {items.length === 0 ? (
                <div className="text-[10px] font-bold tracking-[0.2em] text-zinc-600 p-8 border border-dashed border-white/5 rounded-lg bg-black/20 flex items-center justify-center italic">
                    [ NO ACTIVE DELIBERATIONS ]
                </div>
            ) : (
                <div className="grid gap-6 md:grid-cols-2">
                    {items.map((d, i) => (
                        <motion.div
                            key={d.decision.id}
                            initial={{ opacity: 0, scale: 0.95 }}
                            animate={{ opacity: 1, scale: 1 }}
                            transition={{ duration: 0.4, delay: 0.4 + (index * 0.1) + (i * 0.05) }}
                        >
                            <DecisionCard data={d} />
                        </motion.div>
                    ))}
                </div>
            )}
        </motion.div>
    )

    const nowDecisions = decisions.filter(d => d.decision.horizon === 'NOW')
    const nextDecisions = decisions.filter(d => d.decision.horizon === 'NEXT')
    const laterDecisions = decisions.filter(d => d.decision.horizon === 'LATER')

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-16 max-w-5xl mx-auto pb-24 mt-8"
        >
            <motion.div
                initial={{ x: -20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                transition={{ duration: 0.8, ease: "circOut" }}
            >
                <h1 className="text-4xl font-black tracking-tighter mb-4 text-white">Roadmap Timeline</h1>
                <p className="text-zinc-500 text-xs font-bold uppercase tracking-[0.1em] max-w-2xl leading-relaxed">
                    Institutional view of cascading decisions grouped by horizon.
                    <br />
                    <span className="text-amber-500/80">WARNING:</span> Sorting by priority is strictly prohibited by Governance rules. Execution mapping is strictly sequential.
                </p>
            </motion.div>

            <div className="space-y-20">
                {isLoading ? (
                    <div className="p-20 text-center animate-pulse">
                        <p className="text-[10px] font-black uppercase tracking-[0.5em] text-zinc-600">[ SYNCHRONIZING WITH INSTITUTIONAL REPOSITORY ]</p>
                    </div>
                ) : error ? (
                    <div className="p-20 text-center border border-dashed border-rose-500/30 rounded-2xl bg-rose-500/5">
                        <p className="text-[10px] font-black uppercase tracking-[0.2em] text-rose-500">CRITICAL: CONNECTION TIMEOUT</p>
                        <p className="text-zinc-500 text-[9px] mt-2 font-mono">Institutional Repository is currently unreachable or in locked state.</p>
                    </div>
                ) : (
                    <>
                        {renderGroup('NOW Horizon', nowDecisions, 0)}
                        {renderGroup('NEXT Horizon', nextDecisions, 1)}
                        {renderGroup('LATER Horizon', laterDecisions, 2)}
                    </>
                )}
            </div>
        </motion.div>
    )
}
