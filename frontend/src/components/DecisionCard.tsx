import type { DecisionResponse } from "@/api/client"
import { ShieldAlert, AlertCircle, CheckCircle2 } from "lucide-react"
import { useNavigate } from "react-router-dom"

export function DecisionCard({ data }: { data: DecisionResponse }) {
    const navigate = useNavigate()
    const { decision, policy_signals, result } = data

    const getStatusBlock = () => {
        // Strict, raw colors
        switch (decision.status) {
            case 'EXECUTED': return "bg-emerald-500/10 text-emerald-500 border-emerald-500/50"
            case 'WAITING': return "bg-amber-500/10 text-amber-500 border-amber-500/50"
            case 'KILLED': return "bg-destructive/10 text-destructive border-destructive/50"
            case 'UNDER_REVIEW': return "bg-blue-500/10 text-blue-500 border-blue-500/50"
            default: return "bg-muted text-muted-foreground border-border"
        }
    }

    const hasRedSignal = policy_signals?.some(s => s.level === 'WARNING_RED')
    const hasYellowSignal = policy_signals?.some(s => s.level === 'WARNING_YELLOW')

    return (
        <div
            onClick={() => navigate(`/decision/${decision.id}`)}
            className="flex flex-col gap-2 p-4 border border-border bg-card rounded-md cursor-pointer hover:border-muted-foreground/50 transition-colors"
        >
            <div className="flex justify-between items-start">
                <div className="space-y-1">
                    <h4 className="font-semibold text-foreground tracking-tight">{decision.title}</h4>
                    <span className="text-xs font-mono text-muted-foreground uppercase">ID: {decision.id}</span>
                </div>
                <div className={`px-2 py-0.5 border text-[10px] uppercase font-bold tracking-widest rounded ${getStatusBlock()}`}>
                    {decision.status}
                </div>
            </div>

            <div className="flex items-center gap-4 mt-2">
                <span className="text-xs bg-muted px-2 py-1 rounded font-mono">
                    LEVEL: {decision.level}
                </span>
                <span className="text-xs text-muted-foreground flex items-center gap-1">
                    Decisor: <code className="bg-background px-1 rounded">{decision.decisor_id.substring(0, 8)}...</code>
                </span>
                <div className="ml-auto flex items-center gap-1">
                    {hasRedSignal && <span title="RED Policy Signals Attached"><ShieldAlert className="w-4 h-4 text-destructive" /></span>}
                    {hasYellowSignal && !hasRedSignal && <span title="YELLOW Policy Signals Attached"><AlertCircle className="w-4 h-4 text-amber-500" /></span>}
                    {!hasRedSignal && !hasYellowSignal && <span title="Clean Domain State"><CheckCircle2 className="w-4 h-4 text-emerald-500" /></span>}
                </div>
            </div>

            {result !== decision.status && (
                <div className="text-[10px] text-destructive font-mono mt-1 border-t border-border pt-1">
                    API Result Delta: {result}
                </div>
            )}
        </div>
    )
}
