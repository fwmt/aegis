/**
 * System Status Screen — Read-Only Institutional Awareness
 * AI classified by institutional type with impact differentiation.
 * No actions, no auto-heal, no inferred permissions, no authority.
 */
import { useQuery } from '@tanstack/react-query'
import { Shield, Database, Cpu, Radio, Eye, AlertTriangle, XCircle, FileText, Brain, FlaskConical, Microscope, Gauge } from 'lucide-react'

const API_BASE = 'http://localhost:8000'

interface AIProvider {
    provider: string
    status: string
    authority: string
    entry_stage: string
    inputs: string[]
    outputs: string[]
}

interface AITypeBlock {
    label: string
    impact: string
    active?: AIProvider | null
    shadow?: AIProvider[]
    providers?: AIProvider[]
}

interface SystemStatus {
    environment: string
    lifecycle: string
    governance_state: string
    foundational_act: {
        present: boolean
        organization: string | null
        holding: string | null
        created_at: string | null
        is_dev: boolean | null
    }
    database: { status: string; type: string }
    api: { status: string; version: string }
    ai_types: Record<string, AITypeBlock>
    observability: { telemetry: string; access_logs: string }
    warnings: string[]
}

function Semaphore({ status }: { status: 'green' | 'yellow' | 'red' }) {
    const colors = {
        green: 'bg-emerald-500 shadow-emerald-500/30',
        yellow: 'bg-amber-400 shadow-amber-400/30',
        red: 'bg-red-500 shadow-red-500/30'
    }
    return <div className={`w-3 h-3 rounded-full ${colors[status]} shadow-lg`} />
}

function StatusCard({ title, icon: Icon, semaphore, children }: {
    title: string
    icon: any
    semaphore: 'green' | 'yellow' | 'red'
    children: React.ReactNode
}) {
    return (
        <div className="bg-card border border-border/50 rounded-lg p-5">
            <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                    <Icon className="w-4 h-4 text-muted-foreground" />
                    <h3 className="text-sm font-semibold text-foreground">{title}</h3>
                </div>
                <Semaphore status={semaphore} />
            </div>
            <div className="space-y-1.5 text-xs text-muted-foreground">
                {children}
            </div>
        </div>
    )
}

const impactColors: Record<string, string> = {
    'decision-critical': 'text-red-400 bg-red-500/10 border-red-500/20',
    'advisory': 'text-amber-400 bg-amber-500/10 border-amber-500/20',
    'institutional-memory': 'text-blue-400 bg-blue-500/10 border-blue-500/20',
    'non-critical': 'text-slate-400 bg-slate-500/10 border-slate-500/20'
}

const aiIcons: Record<string, any> = {
    'decision_intelligence': Brain,
    'analytical': FlaskConical,
    'observability': Microscope,
    'experimental': Gauge
}

function ProviderDetail({ p, label }: { p: AIProvider, label: string }) {
    return (
        <div className="bg-background/50 rounded p-3 mb-2 border border-border/30">
            <div className="flex justify-between items-center mb-2">
                <span className="font-semibold text-foreground text-[11px] uppercase tracking-wider">{label}</span>
                <span className={`font-mono text-[11px] ${p.status === 'online' || p.status === 'active' ? 'text-emerald-500' : 'text-muted-foreground'}`}>
                    {p.provider} ({p.status})
                </span>
            </div>

            <div className="grid grid-cols-[80px_1fr] gap-x-2 gap-y-1.5 text-[10px]">
                <span className="text-muted-foreground">Authority:</span>
                <span className="font-mono text-red-500 font-bold tracking-wider">{p.authority}</span>

                <span className="text-muted-foreground">Entry Stage:</span>
                <span className="font-mono text-foreground">{p.entry_stage}</span>

                <span className="text-muted-foreground">Inputs:</span>
                <span className="font-mono text-foreground">{p.inputs.join(', ')}</span>

                <span className="text-muted-foreground">Outputs:</span>
                <span className="font-mono text-foreground">{p.outputs.join(', ')}</span>
            </div>
        </div>
    )
}

function AITypeCard({ typeKey, block }: { typeKey: string; block: AITypeBlock }) {
    const Icon = aiIcons[typeKey] || Cpu
    const impactClass = impactColors[block.impact] || impactColors['non-critical']
    const hasActive = block.active !== null && block.active !== undefined
    const hasProviders = block.providers && block.providers.length > 0
    const semaphore: 'green' | 'yellow' | 'red' =
        hasActive || hasProviders ? 'green' : 'red'

    return (
        <div className="bg-card border border-border/50 rounded-lg p-5 flex flex-col">
            <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                    <Icon className="w-4 h-4 text-muted-foreground" />
                    <h3 className="text-sm font-semibold text-foreground">{block.label}</h3>
                </div>
                <Semaphore status={semaphore} />
            </div>

            <div className="mb-4">
                <span className={`text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded border ${impactClass}`}>
                    {block.impact}
                </span>
            </div>

            <div className="space-y-1 text-xs text-muted-foreground flex-grow">
                {block.active && <ProviderDetail p={block.active} label="Active" />}
                {block.shadow && block.shadow.map((s, i) => (
                    <ProviderDetail key={i} p={s} label={`Shadow ${i + 1}`} />
                ))}
                {block.providers && block.providers.map((p, i) => (
                    <ProviderDetail key={i} p={p} label={`Instrument ${i + 1}`} />
                ))}

                {!hasActive && !hasProviders && (
                    <div className="flex items-center justify-center gap-2 text-muted-foreground bg-background/30 rounded p-4 border border-dashed border-border/30 h-full min-h-[100px]">
                        <XCircle className="w-4 h-4" />
                        <span>No instruments declared</span>
                    </div>
                )}
            </div>
        </div>
    )
}

export function SystemStatus() {
    const { data, isLoading, error } = useQuery<SystemStatus>({
        queryKey: ['systemStatus'],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/system/status`)
            if (!res.ok) throw new Error('Failed to fetch system status')
            return res.json()
        },
        refetchInterval: 10000
    })

    if (isLoading) return <div className="text-muted-foreground text-sm p-8">Loading system status...</div>
    if (error || !data) return <div className="text-destructive text-sm p-8">Failed to load system status</div>

    const envSemaphore = data.environment === 'DEV' ? 'yellow' as const : 'green' as const
    const lifecycleSemaphore = data.lifecycle === 'INITIALIZED' ? 'green' as const : 'red' as const
    const govSemaphore = data.governance_state === 'NORMAL' ? 'green' as const : 'red' as const
    const dbSemaphore = data.database.status === 'connected' ? 'green' as const : 'red' as const
    const apiSemaphore = data.api.status === 'healthy' ? 'green' as const : 'red' as const

    return (
        <div>
            <div className="flex items-center gap-3 mb-6">
                <Shield className="w-5 h-5 text-emerald-500" />
                <h1 className="text-lg font-semibold text-foreground">System Status</h1>
                <span className="text-xs text-muted-foreground ml-2">Read-only institutional awareness</span>
            </div>

            {data.warnings.length > 0 && (
                <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-4 mb-6">
                    <div className="flex items-center gap-2 mb-2">
                        <AlertTriangle className="w-4 h-4 text-amber-500" />
                        <span className="text-sm font-semibold text-amber-500">Warnings</span>
                    </div>
                    {data.warnings.map((w, i) => (
                        <p key={i} className="text-xs text-amber-400 ml-6">{w}</p>
                    ))}
                </div>
            )}

            {/* Infrastructure Status */}
            <h2 className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-3">Infrastructure</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
                <StatusCard title="Environment" icon={Radio} semaphore={envSemaphore}>
                    <div className="flex justify-between"><span>Mode:</span><span className="font-mono text-foreground">{data.environment}</span></div>
                    <div className="flex justify-between"><span>Lifecycle:</span><span className="font-mono text-foreground">{data.lifecycle}</span></div>
                </StatusCard>

                <StatusCard title="Foundational Act" icon={FileText} semaphore={lifecycleSemaphore}>
                    <div className="flex justify-between"><span>Present:</span>
                        <span className="font-mono text-foreground">{data.foundational_act.present ? 'YES' : 'NO'}</span>
                    </div>
                    {data.foundational_act.present && (
                        <>
                            <div className="flex justify-between"><span>Organization:</span><span className="font-mono text-foreground">{data.foundational_act.organization}</span></div>
                            <div className="flex justify-between"><span>Holding:</span><span className="font-mono text-foreground">{data.foundational_act.holding}</span></div>
                            <div className="flex justify-between"><span>DEV:</span><span className="font-mono text-foreground">{data.foundational_act.is_dev ? 'YES' : 'NO'}</span></div>
                        </>
                    )}
                </StatusCard>

                <StatusCard title="Governance" icon={Shield} semaphore={govSemaphore}>
                    <div className="flex justify-between"><span>State:</span>
                        <span className={`font-mono font-bold ${data.governance_state === 'NORMAL' ? 'text-emerald-500' : 'text-red-500'}`}>
                            {data.governance_state}
                        </span>
                    </div>
                </StatusCard>

                <StatusCard title="Database" icon={Database} semaphore={dbSemaphore}>
                    <div className="flex justify-between"><span>Status:</span><span className="font-mono text-foreground">{data.database.status}</span></div>
                    <div className="flex justify-between"><span>Type:</span><span className="font-mono text-foreground">{data.database.type}</span></div>
                </StatusCard>

                <StatusCard title="API" icon={Cpu} semaphore={apiSemaphore}>
                    <div className="flex justify-between"><span>Status:</span><span className="font-mono text-foreground">{data.api.status}</span></div>
                    <div className="flex justify-between"><span>Version:</span><span className="font-mono text-foreground">{data.api.version}</span></div>
                </StatusCard>

                <StatusCard title="Observability" icon={Eye} semaphore={'green'}>
                    <div className="flex justify-between"><span>Telemetry:</span><span className="font-mono text-foreground">{data.observability.telemetry}</span></div>
                    <div className="flex justify-between"><span>Access Logs:</span><span className="font-mono text-foreground">{data.observability.access_logs}</span></div>
                </StatusCard>
            </div>

            {/* AI Institutional Classification */}
            <h2 className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-3">AI Institutional Classification</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {Object.entries(data.ai_types).map(([key, block]) => (
                    <AITypeCard key={key} typeKey={key} block={block} />
                ))}
            </div>

            <p className="text-[10px] text-muted-foreground mt-6 text-center">
                This screen is read-only. No actions, no auto-heal, no authority.
            </p>
        </div>
    )
}
