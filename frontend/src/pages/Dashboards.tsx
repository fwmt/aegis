import { useQuery } from '@tanstack/react-query'
import { analyticsClient } from '@/api/analytics'
import type { GovernanceHealth, DecisionLifecycle, IntelligenceMemory, RiskConflict } from '@/api/analytics'
import { Shield, Activity, Brain, AlertTriangle, TrendingDown, BarChart3, Clock, Layers, Zap, Eye } from 'lucide-react'

/* ─────────── Shared Micro-Components ─────────── */

function MetricCard({ label, value, icon: Icon, color = 'text-emerald-400' }: { label: string; value: string | number; icon: any; color?: string }) {
    return (
        <div className="bg-card border border-border/50 rounded-lg p-4 flex items-start gap-3">
            <div className={`p-2 rounded-md bg-secondary ${color}`}>
                <Icon className="w-4 h-4" />
            </div>
            <div>
                <p className="text-xs text-muted-foreground uppercase tracking-wider">{label}</p>
                <p className="text-2xl font-bold text-foreground mt-0.5">{value}</p>
            </div>
        </div>
    )
}

function BarRow({ label, value, max, color = 'bg-emerald-500' }: { label: string; value: number; max: number; color?: string }) {
    const pct = max > 0 ? Math.round((value / max) * 100) : 0
    return (
        <div className="flex items-center gap-3 text-sm">
            <span className="text-muted-foreground w-32 truncate text-right">{label}</span>
            <div className="flex-1 bg-secondary rounded-full h-3 overflow-hidden">
                <div className={`h-full rounded-full ${color} transition-all`} style={{ width: `${pct}%` }} />
            </div>
            <span className="text-foreground font-mono w-10 text-right">{value}</span>
        </div>
    )
}

function SectionTitle({ children }: { children: React.ReactNode }) {
    return <h3 className="text-xs uppercase tracking-widest text-muted-foreground font-semibold mb-3 mt-6">{children}</h3>
}

function StatusBadge({ status }: { status: string }) {
    const colors: Record<string, string> = {
        PENDING: 'bg-amber-500/20 text-amber-400',
        WAITING: 'bg-orange-500/20 text-orange-400',
        EXECUTED: 'bg-emerald-500/20 text-emerald-400',
        KILLED: 'bg-red-500/20 text-red-400',
        UNDER_REVIEW: 'bg-violet-500/20 text-violet-400',
        NORMAL: 'bg-emerald-500/20 text-emerald-400',
        SAFE_MODE: 'bg-red-500/20 text-red-400',
    }
    return (
        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${colors[status] || 'bg-secondary text-muted-foreground'}`}>
            {status}
        </span>
    )
}

/* ─────────── 1. GOVERNANCE HEALTH ─────────── */

function GovernancePanel({ data }: { data: GovernanceHealth }) {
    const levelEntries = Object.entries(data.decisions_by_level)
    const statusEntries = Object.entries(data.decisions_by_status)
    const maxLevel = Math.max(...levelEntries.map(([, v]) => v), 1)
    const maxStatus = Math.max(...statusEntries.map(([, v]) => v), 1)

    return (
        <div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                <MetricCard label="System State" value={data.system_state} icon={Shield} color={data.system_state === 'SAFE_MODE' ? 'text-red-400' : 'text-emerald-400'} />
                <MetricCard label="Active Decisors" value={data.active_decisors} icon={Zap} />
                <MetricCard label="Total Users" value={data.total_users} icon={Eye} />
                <MetricCard label="Waiting Decisions" value={data.waiting_decisions_count} icon={Clock} color="text-orange-400" />
            </div>

            <SectionTitle>Decisions by Level</SectionTitle>
            <div className="space-y-2">
                {levelEntries.map(([level, count]) => (
                    <BarRow key={level} label={level} value={count} max={maxLevel} color="bg-sky-500" />
                ))}
            </div>

            <SectionTitle>Decisions by Status</SectionTitle>
            <div className="space-y-2">
                {statusEntries.map(([status, count]) => (
                    <BarRow key={status} label={status} value={count} max={maxStatus} color={status === 'EXECUTED' ? 'bg-emerald-500' : status === 'WAITING' ? 'bg-orange-500' : 'bg-sky-500'} />
                ))}
            </div>

            {data.l3_decisions_per_decisor.length > 0 && (
                <>
                    <SectionTitle>L3 Decisions per Decisor</SectionTitle>
                    <div className="space-y-2">
                        {data.l3_decisions_per_decisor.map((d, i) => (
                            <BarRow key={i} label={d.decisor_id.slice(0, 8) + '...'} value={d.count} max={Math.max(...data.l3_decisions_per_decisor.map(x => x.count), 1)} color="bg-violet-500" />
                        ))}
                    </div>
                </>
            )}
        </div>
    )
}

/* ─────────── 2. DECISION LIFECYCLE ─────────── */

function LifecyclePanel({ data }: { data: DecisionLifecycle }) {
    const statusEntries = Object.entries(data.status_distribution)
    const maxStatus = Math.max(...statusEntries.map(([, v]) => v), 1)

    return (
        <div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                <MetricCard label="Total Decisions" value={data.total_decisions} icon={Layers} />
                <MetricCard label="Total Versions" value={data.total_versions} icon={Activity} />
                <MetricCard label="Re-evaluated" value={data.decisions_with_multiple_versions} icon={TrendingDown} color="text-amber-400" />
                <MetricCard label="Append Ratio" value={data.total_decisions > 0 ? (data.total_versions / data.total_decisions).toFixed(1) + 'x' : '0x'} icon={BarChart3} />
            </div>

            <SectionTitle>Status Funnel</SectionTitle>
            <div className="space-y-2">
                {statusEntries.map(([status, count]) => (
                    <BarRow key={status} label={status} value={count} max={maxStatus} color={status === 'EXECUTED' ? 'bg-emerald-500' : status === 'WAITING' ? 'bg-orange-500' : 'bg-sky-500'} />
                ))}
            </div>

            {data.version_counts.length > 0 && (
                <>
                    <SectionTitle>Version History (Top 20)</SectionTitle>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                            <thead>
                                <tr className="text-muted-foreground border-b border-border/50">
                                    <th className="text-left py-2 px-2">Decision</th>
                                    <th className="text-right py-2 px-2">Versions</th>
                                    <th className="text-right py-2 px-2">First</th>
                                    <th className="text-right py-2 px-2">Last</th>
                                </tr>
                            </thead>
                            <tbody>
                                {data.version_counts.map((v, i) => (
                                    <tr key={i} className="border-b border-border/20">
                                        <td className="py-1.5 px-2 font-mono text-muted-foreground">{v.decision_id.slice(0, 8)}...</td>
                                        <td className="py-1.5 px-2 text-right font-bold">{v.versions}</td>
                                        <td className="py-1.5 px-2 text-right text-muted-foreground">{v.first_seen?.slice(0, 10)}</td>
                                        <td className="py-1.5 px-2 text-right text-muted-foreground">{v.last_seen?.slice(0, 10)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            )}

            {data.recent_decisions.length > 0 && (
                <>
                    <SectionTitle>Recent Decisions</SectionTitle>
                    <div className="space-y-1">
                        {data.recent_decisions.slice(0, 10).map((d, i) => (
                            <div key={i} className="flex items-center justify-between text-xs py-1.5 border-b border-border/20">
                                <div className="flex items-center gap-2">
                                    <span className="text-muted-foreground font-mono">{d.id.slice(0, 8)}...</span>
                                    <span className="text-foreground truncate max-w-[200px]">{d.title}</span>
                                </div>
                                <div className="flex items-center gap-2">
                                    <span className="text-muted-foreground">{d.level}</span>
                                    <StatusBadge status={d.status} />
                                </div>
                            </div>
                        ))}
                    </div>
                </>
            )}
        </div>
    )
}

/* ─────────── 3. INTELLIGENCE & MEMORY ─────────── */

function IntelligencePanel({ data }: { data: IntelligenceMemory }) {
    const modelEntries = Object.entries(data.interactions_per_model)
    const maxModel = Math.max(...modelEntries.map(([, v]) => v), 1)

    return (
        <div>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                <MetricCard label="Total Deliberations" value={data.total_ai_interactions} icon={Brain} color="text-violet-400" />
                <MetricCard label="Models Active" value={modelEntries.length} icon={Zap} color="text-sky-400" />
                <MetricCard label="CR Data Points" value={data.cr_timeline.length} icon={TrendingDown} color="text-amber-400" />
            </div>

            {modelEntries.length > 0 && (
                <>
                    <SectionTitle>Deliberations per Model</SectionTitle>
                    <div className="space-y-2">
                        {modelEntries.map(([model, count]) => (
                            <BarRow key={model} label={model} value={count} max={maxModel} color="bg-violet-500" />
                        ))}
                    </div>
                </>
            )}

            {data.cr_timeline.length > 0 && (
                <>
                    <SectionTitle>CR Drift Timeline</SectionTitle>
                    <div className="bg-secondary/50 rounded-lg p-4 h-32 flex items-end gap-1 overflow-x-auto">
                        {data.cr_timeline.slice(-60).map((point, i) => (
                            <div key={i} className="flex flex-col items-center gap-1 min-w-[8px]" title={`CR: ${point.cr} | ${point.timestamp?.slice(0, 10)}`}>
                                <div className="bg-emerald-500 rounded-sm w-2 transition-all"
                                    style={{ height: `${Math.max(point.cr, 5)}%` }} />
                            </div>
                        ))}
                    </div>
                    <p className="text-[10px] text-muted-foreground mt-1">Last {Math.min(data.cr_timeline.length, 60)} CR data points</p>
                </>
            )}

            {data.recent_interactions.length > 0 && (
                <>
                    <SectionTitle>Recent AI Interactions</SectionTitle>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                            <thead>
                                <tr className="text-muted-foreground border-b border-border/50">
                                    <th className="text-left py-2 px-2">Model</th>
                                    <th className="text-left py-2 px-2">Capability</th>
                                    <th className="text-left py-2 px-2">Input Hash</th>
                                    <th className="text-left py-2 px-2">Output Hash</th>
                                    <th className="text-right py-2 px-2">Time</th>
                                </tr>
                            </thead>
                            <tbody>
                                {data.recent_interactions.slice(0, 15).map((r, i) => (
                                    <tr key={i} className="border-b border-border/20">
                                        <td className="py-1.5 px-2 font-mono text-violet-400">{r.model}</td>
                                        <td className="py-1.5 px-2">{r.capability}</td>
                                        <td className="py-1.5 px-2 font-mono text-muted-foreground">{r.input_hash}</td>
                                        <td className="py-1.5 px-2 font-mono text-muted-foreground">{r.output_hash}</td>
                                        <td className="py-1.5 px-2 text-right text-muted-foreground">{r.timestamp?.slice(0, 16)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            )}
        </div>
    )
}

/* ─────────── 4. RISK & CONFLICT ─────────── */

function RiskPanel({ data }: { data: RiskConflict }) {
    const maxBucket = Math.max(...data.cr_distribution.map(d => d.count), 1)

    return (
        <div>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                <MetricCard label="Total Contracts" value={data.total_contracts} icon={Layers} />
                <MetricCard label="Average CR" value={data.avg_cr.toFixed(1)} icon={TrendingDown} color={data.avg_cr < 60 ? 'text-red-400' : data.avg_cr < 75 ? 'text-amber-400' : 'text-emerald-400'} />
                <MetricCard label="High-Risk Decisions" value={data.high_risk_decisions.length} icon={AlertTriangle} color="text-red-400" />
            </div>

            {data.cr_distribution.length > 0 && (
                <>
                    <SectionTitle>CR Distribution</SectionTitle>
                    <div className="space-y-2">
                        {data.cr_distribution.map((d, i) => (
                            <BarRow key={i} label={d.bucket} value={d.count} max={maxBucket}
                                color={d.bucket.includes('CRITICAL') ? 'bg-red-500' : d.bucket.includes('LOW') ? 'bg-orange-500' : d.bucket.includes('MEDIUM') ? 'bg-amber-500' : 'bg-emerald-500'} />
                        ))}
                    </div>
                </>
            )}

            {data.decisions_by_level_and_status.length > 0 && (
                <>
                    <SectionTitle>Level × Status Matrix</SectionTitle>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                            <thead>
                                <tr className="text-muted-foreground border-b border-border/50">
                                    <th className="text-left py-2 px-2">Level</th>
                                    <th className="text-left py-2 px-2">Status</th>
                                    <th className="text-right py-2 px-2">Count</th>
                                </tr>
                            </thead>
                            <tbody>
                                {data.decisions_by_level_and_status.map((d, i) => (
                                    <tr key={i} className="border-b border-border/20">
                                        <td className="py-1.5 px-2 font-bold">{d.level}</td>
                                        <td className="py-1.5 px-2"><StatusBadge status={d.status} /></td>
                                        <td className="py-1.5 px-2 text-right font-mono">{d.count}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            )}

            {data.high_risk_decisions.length > 0 && (
                <>
                    <SectionTitle>High-Risk Decisions (CR &lt; 70)</SectionTitle>
                    <div className="space-y-1">
                        {data.high_risk_decisions.map((d, i) => (
                            <div key={i} className="flex items-center justify-between text-xs py-1.5 border-b border-border/20">
                                <span className="font-mono text-muted-foreground">{d.decision_id.slice(0, 8)}...</span>
                                <div className="flex items-center gap-3">
                                    <span>{d.level}</span>
                                    <span className="text-red-400 font-bold">CR: {d.cr}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </>
            )}
        </div>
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

import { useState } from 'react'

export function Dashboards() {
    const [activeTab, setActiveTab] = useState<TabId>('governance')

    const governance = useQuery({ queryKey: ['analytics', 'governance'], queryFn: analyticsClient.getGovernance, refetchInterval: 15000 })
    const lifecycle = useQuery({ queryKey: ['analytics', 'lifecycle'], queryFn: analyticsClient.getLifecycle, refetchInterval: 15000 })
    const intelligence = useQuery({ queryKey: ['analytics', 'intelligence'], queryFn: analyticsClient.getIntelligence, refetchInterval: 15000 })
    const risk = useQuery({ queryKey: ['analytics', 'risk'], queryFn: analyticsClient.getRisk, refetchInterval: 15000 })

    const isLoading = governance.isLoading || lifecycle.isLoading || intelligence.isLoading || risk.isLoading

    return (
        <div>
            <div className="mb-6">
                <h1 className="text-lg font-semibold text-foreground tracking-tight">Institutional Dashboards</h1>
                <p className="text-xs text-muted-foreground mt-0.5 tracking-wide uppercase">Read-only mirrors — awareness without agency</p>
            </div>

            {/* Tab Navigation */}
            <div className="flex gap-1 mb-6 bg-secondary/50 rounded-lg p-1 w-fit">
                {TABS.map(tab => (
                    <button key={tab.id} onClick={() => setActiveTab(tab.id)}
                        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all
                            ${activeTab === tab.id ? 'bg-card text-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'}`}>
                        <tab.icon className="w-3 h-3" />
                        {tab.label}
                    </button>
                ))}
            </div>

            {isLoading && (
                <div className="flex items-center justify-center py-20 text-muted-foreground text-sm">
                    <Activity className="w-4 h-4 animate-spin mr-2" /> Loading analytics...
                </div>
            )}

            {!isLoading && activeTab === 'governance' && governance.data && <GovernancePanel data={governance.data} />}
            {!isLoading && activeTab === 'lifecycle' && lifecycle.data && <LifecyclePanel data={lifecycle.data} />}
            {!isLoading && activeTab === 'intelligence' && intelligence.data && <IntelligencePanel data={intelligence.data} />}
            {!isLoading && activeTab === 'risk' && risk.data && <RiskPanel data={risk.data} />}
        </div>
    )
}
