import type { PolicySignal } from "@/api/client"
import { AlertCircle, CheckCircle2, Info } from "lucide-react"

export function PolicySignalPanel({ signals }: { signals: PolicySignal[] | undefined }) {
    if (!signals || signals.length === 0) {
        return (
            <div className="border border-border p-4 rounded-md text-sm text-muted-foreground bg-card/50">
                No active policy signals detected from the Governance Engine.
            </div>
        )
    }

    const getSeverityStyles = (level: string) => {
        switch (level) {
            case 'WARNING_RED':
                return "border-destructive text-destructive-foreground bg-destructive/10"
            case 'WARNING_YELLOW':
                return "border-amber-500/50 text-amber-500 bg-amber-500/10"
            case 'INFO_GREEN':
                return "border-emerald-500/50 text-emerald-500 bg-emerald-500/10"
            default:
                return "border-border bg-card text-foreground"
        }
    }

    const getIcon = (level: string) => {
        switch (level) {
            case 'WARNING_RED': return <AlertCircle className="w-5 h-5 text-destructive shrink-0 mt-0.5" />
            case 'WARNING_YELLOW': return <AlertCircle className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" />
            case 'INFO_GREEN': return <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
            default: return <Info className="w-5 h-5 text-muted-foreground shrink-0 mt-0.5" />
        }
    }

    return (
        <div className="space-y-3">
            <h3 className="text-sm font-semibold tracking-wide uppercase text-muted-foreground mb-4">
                Active Governance Signals
            </h3>
            <div className="flex flex-col gap-3">
                {signals.map((signal, idx) => (
                    <div
                        key={`${signal.policy_name}-${idx}`}
                        className={`flex items-start gap-3 p-4 border rounded-md ${getSeverityStyles(signal.level)}`}
                    >
                        {getIcon(signal.level)}
                        <div className="space-y-1">
                            <div className="flex items-center gap-2">
                                <span className="font-mono text-xs font-bold uppercase">{signal.policy_name}</span>
                                <span className="text-[10px] opacity-70 border px-1.5 rounded-sm">
                                    {signal.level.replace('WARNING_', '')}
                                </span>
                            </div>
                            <p className="text-sm font-medium leading-relaxed">
                                {signal.message}
                            </p>
                            {/* Raw Context Render for Institutional Mirroring */}
                            {Object.keys(signal.context || {}).length > 0 && (
                                <pre className="mt-2 text-[10px] opacity-80 bg-background/50 p-2 rounded overflow-x-auto">
                                    {JSON.stringify(signal.context, null, 2)}
                                </pre>
                            )}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    )
}
