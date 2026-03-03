import { useState } from "react"
import { apiClient } from "@/api/client"
import type { DecisionResponse, ApiError } from "@/api/client"
import { Loader2 } from "lucide-react"

interface ActionAreaProps {
    data: DecisionResponse
    onRefresh: (updated: DecisionResponse) => void
}

export function ActionArea({ data, onRefresh }: ActionAreaProps) {
    const [isLoading, setIsLoading] = useState(false)
    const [apiError, setApiError] = useState<ApiError | null>(null)

    const canPropose = data.decision.status === 'PENDING'
    const canExecute = data.decision.status === 'WAITING' || data.decision.status === 'PENDING'

    const handleAction = async (action: 'propose' | 'execute') => {
        setIsLoading(true)
        setApiError(null)

        try {
            let res: DecisionResponse;
            if (action === 'propose') {
                res = await apiClient.proposeDecision({
                    possibility_id: data.decision.possibility_id,
                    level: data.decision.level,
                    decisor_id: data.decision.decisor_id
                })
            } else {
                res = await apiClient.executeDecision({
                    decision_id: data.decision.id,
                    executor_id: data.decision.decisor_id
                })
            }
            onRefresh(res)
        } catch (e: any) {
            // Institutional requirement: Domain errors must be shown verbatim.
            setApiError({
                status: e.status || 500,
                message: e.message || 'Unknown Server Error',
                details: e.details || 'No additional details provided from API.'
            })
        } finally {
            setIsLoading(false)
        }
    }

    return (
        <div className="bg-muted/10 border border-border p-6 rounded-md space-y-6">
            <h3 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground">Action Area</h3>

            {/* API-driven Error Surface */}
            {apiError && (
                <div className="p-4 bg-destructive text-destructive-foreground rounded-md text-sm border border-destructive/80 space-y-2">
                    <p className="font-bold flex items-center gap-2">
                        HTTP {apiError.status}
                        <span className="font-normal opacity-80">| DOMAIN REJECTION</span>
                    </p>
                    <p>{apiError.message}</p>
                    <pre className="text-[10px] mt-2 bg-black/20 p-2 rounded overflow-x-auto">
                        {apiError.details}
                    </pre>
                </div>
            )}

            <div className="flex gap-4">
                <button
                    onClick={() => handleAction('propose')}
                    disabled={isLoading || !canPropose}
                    className="flex-1 px-4 py-2 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 disabled:opacity-50 disabled:pointer-events-none border border-amber-500/50 rounded font-semibold tracking-wide text-sm transition-colors"
                >
                    {isLoading ? <Loader2 className="w-4 h-4 animate-spin mx-auto" /> : 'FORCE PROPOSE API'}
                </button>

                <button
                    onClick={() => handleAction('execute')}
                    disabled={isLoading || !canExecute}
                    className="flex-1 px-4 py-2 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 disabled:opacity-50 disabled:pointer-events-none border border-emerald-500/50 rounded font-semibold tracking-wide text-sm transition-colors"
                >
                    {isLoading ? <Loader2 className="w-4 h-4 animate-spin mx-auto" /> : 'FORCE EXECUTE API'}
                </button>
            </div>
            <p className="text-[10px] text-muted-foreground/70 uppercase">
                Buttons blindly request execution to REST. Outcomes strictly determined by domain backend.
            </p>
        </div>
    )
}
