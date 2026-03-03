'use client'

import { useQuery } from '@tanstack/react-query'
import { Shield, Activity, Brain, AlertTriangle, TrendingDown, BarChart3, Clock, Layers, Zap, Eye } from 'lucide-react'
import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'


/* ─────────── Shared Micro-Components ─────────── */

function MetricCard({ label, value, icon: Icon, color = 'text-cyan-400' }: { label: string; value: string | number; icon: any; color?: string }) {
    return (
        <div className="glass-panel rounded-xl p-5 flex items-start gap-4 transition-all hover:border-cyan-500/30 group">
            <div className={`p-2.5 rounded-lg bg-black/40 border border-white/5 ${color} group-hover:scale-110 transition-transform shadow-inner`}>
                <Icon className="w-5 h-5 shadow-[0_0_10px_currentColor/30]" />
            </div>
            <div>
                <p className="text-[10px] text-zinc-500 uppercase tracking-[0.2em] font-black mb-1.5 leading-none">{label}</p>
                <p className="text-3xl font-black tracking-tighter text-white leading-none tabular-nums">{value}</p>
            </div>
        </div>
    )
}

function BarRow({ label, value, max, color = 'bg-cyan-400' }: { label: string; value: number; max: number; color?: string }) {
    const pct = max > 0 ? Math.round((value / max) * 100) : 0
    return (
        <div className="flex items-center gap-4 text-sm group/row">
            <span className="text-zinc-500 w-32 truncate text-right font-black text-[10px] tracking-widest uppercase group-hover/row:text-zinc-300 transition-colors tabular-nums">{label}</span>
            <div className="flex-1 bg-black/40 border border-white/5 rounded-full h-1.5 overflow-hidden shadow-inner">
                <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${pct}%` }}
                    transition={{ duration: 1, ease: "circOut" }}
                    className={`h-full rounded-full ${color} shadow-[0_0_8px_rgba(34,211,238,0.2)]`}
                />
            </div>
            <span className="text-white font-black font-mono text-xs w-10 text-right tabular-nums">{value}</span>
        </div>
    )
}

function SectionTitle({ children }: { children: React.ReactNode }) {
    return (
        <div className="flex items-center gap-4 mb-6 mt-12">
            <div className="h-[1px] flex-1 bg-gradient-to-r from-transparent via-white/10 to-transparent" />
            <h3 className="text-[10px] uppercase tracking-[0.4em] text-zinc-500 font-black whitespace-nowrap">{children}</h3>
            <div className="h-[1px] flex-1 bg-gradient-to-r from-transparent via-white/10 to-transparent" />
        </div>
    )
}

function StatusBadge({ status }: { status: string }) {
    const colors: Record<string, string> = {
        PENDING: 'bg-amber-500/10 border-amber-500/30 text-amber-500',
        WAITING: 'bg-orange-500/10 border-orange-500/30 text-orange-500',
        EXECUTED: 'bg-emerald-500/10 border-emerald-500/30 text-emerald-500',
        KILLED: 'bg-destructive/10 border-destructive/30 text-destructive',
    }
    return (
        <span className={`px-2 py-0.5 rounded border text-[9px] font-black uppercase tracking-[0.15em] ${colors[status] || 'bg-muted text-muted-foreground border-border'}`}>
            {status}
        </span>
    )
}

/* ─────────── 1. GOVERNANCE HEALTH ─────────── */

function GovernancePanel({ data }: { data: any }) {
    const levelEntries = Object.entries(data.decisions_by_level)
    const statusEntries = Object.entries(data.decisions_by_status)
    const maxLevel = Math.max(...levelEntries.map(([, v]) => v as number), 1)
    const maxStatus = Math.max(...statusEntries.map(([, v]) => v as number), 1)

    return (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <MetricCard label="System State" value={data.system_state} icon={Shield} color={data.system_state === 'SAFE_MODE' ? 'text-rose-500' : 'text-emerald-400'} />
                <MetricCard label="Active Decisors" value={data.active_decisors} icon={Zap} color="text-cyan-400" />
                <MetricCard label="Total Users" value={data.total_users} icon={Eye} color="text-zinc-400" />
                <MetricCard label="Waiting Decisions" value={data.waiting_decisions_count} icon={Clock} color="text-amber-500" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
                <div>
                    <SectionTitle>Decisions by Level</SectionTitle>
                    <div className="space-y-4 p-6 bg-black/20 border border-white/5 rounded-xl shadow-inner">
                        {levelEntries.map(([level, count]) => (
                            <BarRow key={level} label={level} value={count as number} max={maxLevel} color="bg-cyan-500" />
                        ))}
                    </div>
                </div>

                <div>
                    <SectionTitle>Decisions by Status</SectionTitle>
                    <div className="space-y-4 p-6 bg-black/20 border border-white/5 rounded-xl shadow-inner">
                        {statusEntries.map(([status, count]) => (
                            <BarRow key={status} label={status} value={count as number} max={maxStatus} color={status === 'EXECUTED' ? 'bg-emerald-500' : 'bg-zinc-600'} />
                        ))}
                    </div>
                </div>
            </div>
        </motion.div>
    )
}

/* ─────────── 2. DECISION LIFECYCLE ─────────── */

function LifecyclePanel({ data }: { data: any }) {
    const statusEntries = Object.entries(data.status_distribution)
    const maxStatus = Math.max(...statusEntries.map(([, v]) => v as number), 1)

    return (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <MetricCard label="Total Decisions" value={data.total_decisions} icon={Layers} color="text-cyan-400" />
                <MetricCard label="Total Versions" value={data.total_versions} icon={Activity} color="text-emerald-400" />
                <MetricCard label="Re-evaluated" value={data.decisions_with_multiple_versions} icon={TrendingDown} color="text-amber-500" />
                <MetricCard label="Append Ratio" value={data.total_decisions > 0 ? (data.total_versions / data.total_decisions).toFixed(1) + 'x' : '0x'} icon={BarChart3} color="text-zinc-400" />
            </div>

            <SectionTitle>Status Funnel Telemetry</SectionTitle>
            <div className="max-w-2xl mx-auto space-y-5 p-8 glass-panel rounded-2xl shadow-inner">
                {statusEntries.map(([status, count]) => (
                    <BarRow key={status} label={status} value={count as number} max={maxStatus} color={status === 'EXECUTED' ? 'bg-emerald-500' : 'bg-cyan-500'} />
                ))}
            </div>
        </motion.div>
    )
}

/* ─────────── 3. INTELLIGENCE ENGINE ─────────── */

function IntelligencePanel({ data }: { data: any }) {
    const providerEntries = Object.entries(data.provider_usage)
    const maxProvider = Math.max(...providerEntries.map(([, v]) => v as number), 1)

    return (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <MetricCard label="Evaluations" value={data.total_evaluations} icon={Brain} color="text-cyan-400" />
                <MetricCard label="Confidence" value={`${data.average_confidence}%`} icon={Zap} color={data.average_confidence > 80 ? 'text-emerald-400' : 'text-amber-400'} />
                <MetricCard label="AI Vetoes" value={data.ai_vetoed_count} icon={Shield} color="text-rose-500" />
                <MetricCard label="Overrides" value={data.human_override_count} icon={Eye} color="text-amber-500" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
                <div>
                    <SectionTitle>LLM Provider Load</SectionTitle>
                    <div className="space-y-4 p-6 glass-panel rounded-xl shadow-inner">
                        {providerEntries.map(([provider, count]) => (
                            <BarRow key={provider} label={provider} value={count as number} max={maxProvider} color="bg-cyan-500" />
                        ))}
                    </div>
                </div>

                <div>
                    <SectionTitle>Real-time Evaluation Stream</SectionTitle>
                    <div className="divide-y divide-white/5 bg-black/20 border border-white/5 rounded-xl shadow-inner overflow-hidden">
                        {data.recent_evaluations.map((evalObj: any, idx: number) => (
                            <div key={idx} className="flex items-center justify-between p-4 hover:bg-white/5 transition-colors group">
                                <div className="flex flex-col">
                                    <span className="text-[11px] font-black text-white uppercase tracking-widest group-hover:text-cyan-400 transition-colors">{evalObj.agent}</span>
                                    <span className="text-[9px] text-zinc-600 font-mono uppercase tracking-tighter">Instance: {evalObj.decision_id}</span>
                                </div>
                                <span className={`px-2 py-1 text-[10px] font-mono font-black border rounded-sm ${evalObj.score > 70 ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-rose-500/10 text-rose-500 border-rose-500/20'}`}>
                                    CONF: {evalObj.score}%
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </motion.div>
    )
}

/* ─────────── 4. RISK & CONFLICT ─────────── */

function RiskPanel({ data }: { data: any }) {
    const policyEntries = Object.entries(data.critical_policies)
    const maxPolicy = Math.max(...policyEntries.map(([, v]) => v as number), 1)

    return (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <MetricCard label="System Risk" value={`${data.system_risk_score}%`} icon={AlertTriangle} color={data.system_risk_score > 50 ? 'text-rose-500' : 'text-emerald-400'} />
                <MetricCard label="RED Signals" value={data.active_red_signals} icon={Shield} color="text-rose-500" />
                <MetricCard label="Yellow Signals" value={data.active_yellow_signals} icon={AlertTriangle} color="text-amber-500" />
                <MetricCard label="Escalation" value={data.escalation_rate} icon={TrendingDown} color="text-rose-400" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
                <div>
                    <SectionTitle>Critical Policy Violations</SectionTitle>
                    <div className="space-y-4 p-6 bg-rose-500/5 border border-rose-500/20 rounded-xl shadow-inner uppercase">
                        {policyEntries.map(([policy, count]) => (
                            <BarRow key={policy} label={policy} value={count as number} max={maxPolicy} color="bg-rose-500" />
                        ))}
                    </div>
                </div>

                <div>
                    <SectionTitle>Vulnerable Decision Nodes</SectionTitle>
                    <div className="space-y-3">
                        {data.high_risk_decisions.map((riskObj: any, idx: number) => (
                            <div key={idx} className="flex flex-col p-4 bg-zinc-900/40 border-l-2 border-rose-500/50 rounded-r-lg group hover:bg-rose-500/5 transition-all">
                                <div className="flex items-center justify-between mb-2">
                                    <span className="text-[11px] font-black text-white uppercase tracking-widest flex items-center gap-2 group-hover:text-rose-400">
                                        <AlertTriangle className="w-3.5 h-3.5" /> {riskObj.title}
                                    </span>
                                    <div className="flex gap-2">
                                        <StatusBadge status={riskObj.risk_level} />
                                    </div>
                                </div>
                                <div className="flex justify-between items-center text-[9px] text-zinc-600 font-black tracking-widest uppercase">
                                    <span>Node: {riskObj.id}</span>
                                    <span className="text-amber-500/70">{riskObj.signal_count} CRITICAL SIGNALS</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </motion.div>
    )
}

/* ─────────── MAIN DASHBOARD PAGE ─────────── */

const TABS = [
    { id: 'governance', label: 'Governance', icon: Shield },
    { id: 'lifecycle', label: 'Lifecycle', icon: Activity },
    { id: 'intelligence', label: 'Intelligence', icon: Brain },
    { id: 'risk', label: 'Risk & Conflict', icon: AlertTriangle },
] as const

type TabId = typeof TABS[number]['id']

import { apiClient } from '@/lib/api'

export default function Dashboards() {
    const [activeTab, setActiveTab] = useState<TabId>('governance')

    const { data: governanceData, isLoading: isLoadingGov } = useQuery({
        queryKey: ['analytics', 'governance'],
        queryFn: () => apiClient.getAnalytics('governance'),
        refetchInterval: 10000
    })

    const { data: lifecycleData, isLoading: isLoadingLife } = useQuery({
        queryKey: ['analytics', 'lifecycle'],
        queryFn: () => apiClient.getAnalytics('lifecycle'),
        enabled: activeTab === 'lifecycle',
        refetchInterval: 30000
    })

    const { data: intelligenceData, isLoading: isLoadingIntel } = useQuery({
        queryKey: ['analytics', 'intelligence'],
        queryFn: () => apiClient.getAnalytics('intelligence'),
        enabled: activeTab === 'intelligence',
        refetchInterval: 15000
    })

    const { data: riskData, isLoading: isLoadingRisk } = useQuery({
        queryKey: ['analytics', 'risk'],
        queryFn: () => apiClient.getAnalytics('risk'),
        enabled: activeTab === 'risk',
        refetchInterval: 20000
    })

    const isLoading = (activeTab === 'governance' && isLoadingGov) ||
        (activeTab === 'lifecycle' && isLoadingLife) ||
        (activeTab === 'intelligence' && isLoadingIntel) ||
        (activeTab === 'risk' && isLoadingRisk)

    return (
        <div className="max-w-7xl mx-auto space-y-10 pb-20">
            <div className="space-y-4">
                <div className="flex items-center gap-3">
                    <div className="h-6 w-1 bg-cyan-500 rounded-full shadow-[0_0_10px_rgba(34,211,238,0.5)]" />
                    <h1 className="text-4xl font-black tracking-tighter text-white uppercase italic">Institutional Dashboards</h1>
                </div>
                <div className="flex items-center gap-4">
                    <p className="text-[10px] font-black text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-3 py-1 rounded-sm tracking-[0.2em] uppercase">
                        Read-Only Mirror // Real-time Synchronization Enabled
                    </p>
                    <p className="text-[10px] font-black text-zinc-500 tracking-[0.15em] uppercase">
                        Aegis OS v4.2.0 // Core Telemetry Feed
                    </p>
                </div>
            </div>

            <div className="flex gap-2 p-1.5 glass-panel border border-white/5 rounded-xl w-fit">
                {TABS.map(tab => (
                    <button key={tab.id} onClick={() => setActiveTab(tab.id)}
                        className={`flex items-center gap-2 px-6 py-2.5 rounded-lg text-[10px] font-black uppercase tracking-[0.2em] transition-all
                            ${activeTab === tab.id
                                ? 'bg-white text-black shadow-[0_0_20px_rgba(255,255,255,0.2)]'
                                : 'text-zinc-500 hover:text-white hover:bg-white/5'}`}>
                        <tab.icon className="w-4 h-4" />
                        {tab.label}
                    </button>
                ))}
            </div>

            <div className="glass-panel p-8 md:p-12 rounded-2xl shadow-2xl relative overflow-hidden min-h-[600px] border border-white/5">
                {/* Visual decoration */}
                <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-cyan-500/5 rounded-full blur-[120px] pointer-events-none -mr-48 -mt-48" />
                <div className="absolute bottom-0 left-0 w-[500px] h-[500px] bg-emerald-500/5 rounded-full blur-[120px] pointer-events-none -ml-48 -mb-48" />

                <div className="relative z-10">
                    <AnimatePresence mode="wait">
                        <motion.div
                            key={activeTab}
                            initial={{ opacity: 0, x: 10 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: -10 }}
                            transition={{ duration: 0.2 }}
                        >
                            {isLoading ? (
                                <div className="p-20 text-center animate-pulse">
                                    <p className="text-[10px] font-black uppercase tracking-[0.4em] text-zinc-600">[ SYNCHRONIZING TELEMETRY STREAM ]</p>
                                </div>
                            ) : (
                                <>
                                    {activeTab === 'governance' && <GovernancePanel data={governanceData} />}
                                    {activeTab === 'lifecycle' && <LifecyclePanel data={lifecycleData} />}
                                    {activeTab === 'intelligence' && <IntelligencePanel data={intelligenceData} />}
                                    {activeTab === 'risk' && <RiskPanel data={riskData} />}
                                </>
                            )}
                        </motion.div>
                    </AnimatePresence>
                </div>
            </div>
        </div>
    )
}
