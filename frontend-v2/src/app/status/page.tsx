'use client'

import { Shield, Database, Cpu, Radio, Eye, AlertTriangle, XCircle, FileText, Brain, FlaskConical, Microscope, Gauge } from 'lucide-react'

import { apiClient } from '@/lib/api'
import { useQuery } from '@tanstack/react-query'

function Semaphore({ status }: { status: 'green' | 'yellow' | 'red' }) {
    const colors = {
        green: 'bg-emerald-500 shadow-emerald-500/40',
        yellow: 'bg-amber-400 shadow-amber-400/40',
        red: 'bg-destructive shadow-destructive/40'
    }
    return <div className={`w-3.5 h-3.5 rounded-full ${colors[status]} shadow-lg animate-pulse`} />
}

function StatusCard({ title, icon: Icon, semaphore, children }: {
    title: string
    icon: any
    semaphore: 'green' | 'yellow' | 'red'
    children: React.ReactNode
}) {
    return (
        <div className="bg-card border border-border/60 shadow-sm rounded-xl p-6 hover:shadow-md transition-shadow">
            <div className="flex items-center justify-between mb-4 pb-3 border-b border-border/40">
                <div className="flex items-center gap-3">
                    <Icon className="w-5 h-5 text-muted-foreground/80" />
                    <h3 className="text-sm font-black uppercase tracking-widest text-foreground">{title}</h3>
                </div>
                <Semaphore status={semaphore} />
            </div>
            <div className="space-y-2.5 text-xs text-muted-foreground font-medium">
                {children}
            </div>
        </div>
    )
}

function ProviderDetail({ p, label }: { p: any, label: string }) {
    return (
        <div className="bg-muted/30 rounded-lg p-4 border border-border/50 shadow-inner">
            <div className="flex justify-between items-center mb-3">
                <span className="font-black text-foreground text-xs uppercase tracking-widest">{label}</span>
                <span className={`font-mono text-[11px] px-2 py-0.5 border rounded ${p.status === 'online' ? 'text-emerald-500 border-emerald-500/30 bg-emerald-500/10' : 'text-muted-foreground'}`}>
                    {p.provider} ({p.status})
                </span>
            </div>

            <div className="grid grid-cols-[90px_1fr] gap-x-3 gap-y-2 text-[11px]">
                <span className="text-muted-foreground font-bold">Authority:</span>
                <span className="font-mono text-amber-500 font-bold tracking-wider">{p.authority}</span>

                <span className="text-muted-foreground font-bold">Entry Stage:</span>
                <span className="font-mono text-foreground">{p.entry_stage}</span>
            </div>
        </div>
    )
}

function AITypeCard({ typeKey, block }: { typeKey: string; block: any }) {
    const hasActive = block.active !== null && block.active !== undefined
    const semaphore = hasActive ? 'green' : 'red'

    return (
        <div className="bg-card border border-border/60 shadow-sm rounded-xl p-6">
            <div className="flex items-center justify-between mb-4 pb-3 border-b border-border/40">
                <div className="flex items-center gap-3">
                    <Brain className="w-5 h-5 text-muted-foreground/80" />
                    <h3 className="text-sm font-black uppercase tracking-widest text-foreground">{block.label}</h3>
                </div>
                <Semaphore status={semaphore} />
            </div>

            <div className="mb-5">
                <span className="text-[10px] font-black font-mono uppercase tracking-widest px-2.5 py-1 rounded border text-red-500 bg-red-500/10 border-red-500/30">
                    {block.impact}
                </span>
            </div>

            <div className="space-y-3">
                {block.active && <ProviderDetail p={block.active} label="Active Instrument" />}

                {!hasActive && (
                    <div className="flex items-center justify-center gap-2 text-muted-foreground bg-secondary/40 rounded-lg p-6 border border-dashed border-border/50">
                        <XCircle className="w-5 h-5" />
                        <span className="font-bold text-xs uppercase tracking-widest">No instruments declared</span>
                    </div>
                )}
            </div>
        </div>
    )
}

export default function SystemStatus() {
    const { data: status, isLoading: isLoadingStatus } = useQuery({
        queryKey: ['system', 'status'],
        queryFn: () => apiClient.getSystemStatus(),
        refetchInterval: 10000
    })

    const { data: suggestions } = useQuery({
        queryKey: ['system', 'suggestions'],
        queryFn: () => apiClient.getAiSuggestions(),
        refetchInterval: 30000
    })

    if (isLoadingStatus || !status) {
        return <div className="p-24 text-center text-[10px] font-black uppercase tracking-[0.5em] text-muted-foreground mt-20 animate-pulse">[ SCANNING INSTITUTIONAL INFRASTRUCTURE ]</div>
    }

    return (
        <div className="max-w-6xl mx-auto pb-24">
            <div className="flex items-center gap-3 mb-8 bg-card border border-border p-6 rounded-xl shadow-md">
                <Shield className="w-8 h-8 text-primary" />
                <div>
                    <h1 className="text-2xl font-black text-foreground tracking-tight">System Status</h1>
                    <span className="text-xs text-muted-foreground font-bold uppercase tracking-widest opacity-80">Read-only institutional awareness</span>
                </div>
            </div>

            {status.warnings.length > 0 && (
                <div className="bg-amber-500/10 border-l-4 border-amber-500 p-6 mb-8 rounded-r-xl shadow-sm">
                    <div className="flex items-center gap-2 mb-2">
                        <AlertTriangle className="w-5 h-5 text-amber-500" />
                        <span className="font-black text-amber-500 tracking-widest uppercase text-sm">Institutional Warnings</span>
                    </div>
                    {status.warnings.map((w, i) => (
                        <p key={i} className="text-sm font-medium text-amber-400/90 ml-7">{w}</p>
                    ))}
                </div>
            )}

            <h2 className="text-xs font-black text-muted-foreground border-b border-border/50 pb-2 uppercase tracking-[0.2em] mb-6 pl-2">Infrastructure Diagnostics</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
                <StatusCard title="Environment" icon={Radio} semaphore="yellow">
                    <div className="flex justify-between items-center py-1"><span>Mode:</span><span className="font-mono text-foreground font-bold bg-muted px-2 rounded-sm">{status.environment}</span></div>
                    <div className="flex justify-between items-center py-1"><span>Lifecycle:</span><span className="font-mono text-emerald-500 font-bold bg-emerald-500/10 px-2 rounded-sm">{status.lifecycle}</span></div>
                </StatusCard>

                <StatusCard title="Foundational Act" icon={FileText} semaphore="green">
                    <div className="flex justify-between items-center py-1"><span>Present:</span><span className="font-mono text-emerald-500 font-bold">{status.foundational_act.present ? 'YES' : 'NO'}</span></div>
                    <div className="flex justify-between items-center py-1"><span>Org:</span><span className="font-mono text-foreground font-bold">{status.foundational_act.organization_name || 'UNDECLARED'}</span></div>
                    <div className="flex justify-between items-center py-1"><span>DEV:</span><span className="font-mono text-amber-500 font-bold">{status.foundational_act.is_dev ? 'YES' : 'NO'}</span></div>
                </StatusCard>

                <StatusCard title="Governance" icon={Shield} semaphore="green">
                    <div className="flex justify-between items-center py-1">
                        <span>State:</span>
                        <span className="font-mono font-black text-emerald-500 uppercase tracking-widest bg-emerald-500/10 px-2 border border-emerald-500/20 rounded-sm">
                            {status.governance_state}
                        </span>
                    </div>
                </StatusCard>

                <StatusCard title="Database" icon={Database} semaphore="green">
                    <div className="flex justify-between items-center py-1"><span>Status:</span><span className="font-mono text-emerald-500 font-bold">{status.database.status}</span></div>
                    <div className="flex justify-between items-center py-1"><span>Type:</span><span className="font-mono text-muted-foreground">{status.database.type}</span></div>
                </StatusCard>

                <StatusCard title="API Core" icon={Cpu} semaphore="green">
                    <div className="flex justify-between items-center py-1"><span>Status:</span><span className="font-mono text-emerald-500 font-bold">{status.api.status}</span></div>
                    <div className="flex justify-between items-center py-1"><span>Version:</span><span className="font-mono text-muted-foreground">{status.api.version}</span></div>
                </StatusCard>

                <StatusCard title="Observability" icon={Eye} semaphore="green">
                    <div className="flex justify-between items-center py-1"><span>Telemetry:</span><span className="font-mono text-sky-500 font-bold bg-sky-500/10 px-2 rounded">{status.observability.telemetry}</span></div>
                </StatusCard>
            </div>

            <h2 className="text-xs font-black text-muted-foreground border-b border-border/50 pb-2 uppercase tracking-[0.2em] mb-6 pl-2">AI Institutional Classification</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {Object.entries(status.ai_types).map(([key, block]: [string, any]) => (
                    <AITypeCard key={key} typeKey={key} block={block} />
                ))}
            </div>

            {suggestions && suggestions.length > 0 && (
                <div className="mt-16">
                    <h2 className="text-xs font-black text-amber-500 border-b border-amber-500/50 pb-2 uppercase tracking-[0.2em] mb-6 pl-2 flex items-center gap-2">
                        <Brain className="w-4 h-4" /> AI Advisory Suggestions
                    </h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {suggestions.map((s) => (
                            <div key={s.id} className="bg-amber-500/5 border border-amber-500/20 rounded-xl p-5 group hover:bg-amber-500/10 transition-all">
                                <div className="flex justify-between items-start mb-3">
                                    <span className="text-[10px] font-black uppercase tracking-widest text-amber-500 bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">{s.suggestion_type}</span>
                                    {s.requires_decision && <span className="text-[9px] font-black uppercase text-rose-500 animate-pulse">Action Required</span>}
                                </div>
                                <p className="text-xs text-zinc-300 mb-4 leading-relaxed">{s.technical_rationale}</p>
                                <div className="grid grid-cols-2 gap-2">
                                    {Object.entries(s.data).map(([k, v]) => (
                                        <div key={k} className="flex flex-col">
                                            <span className="text-[8px] uppercase text-zinc-600 font-black">{k}</span>
                                            <span className="text-[10px] font-mono text-zinc-400">{v}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className="mt-16 text-center border-t border-border pt-8">
                <p className="text-[10px] font-mono text-muted-foreground uppercase tracking-widest">
                    Execution boundary maintained: No automated control vectors.
                </p>
            </div>
        </div>
    )
}
