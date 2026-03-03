'use client'

import { useState } from "react"
import { apiClient } from "@/lib/api"
import type { DecisionResponse, ApiError } from "@/lib/api"
import { Loader2 } from "lucide-react"

interface ActionAreaProps {
    data: DecisionResponse
    onRefresh: (updated: DecisionResponse) => void
}

/**
 * Canonical system decisor UUID.
 * Must always be a valid UUID to satisfy domain invariants.
 */
const SYSTEM_DECISOR_ID = '00000000-0000-0000-0000-000000000000'

export function ActionArea({ data, onRefresh }: ActionAreaProps) {
    const [isLoading, setIsLoading] = useState(false)
    const [apiError, setApiError] = useState<ApiError | null>(null)

    const status = data.decision.status

    const canPropose = status === 'PENDING'
    const canExecute = status === 'WAITING'

    const handleAction = async (action: 'propose' | 'execute') => {
        if (isLoading) return

        setIsLoading(true)
        setApiError(null)

        try {
            let res: DecisionResponse

            if (action === 'propose') {
                /**
                 * PROPOSE
                 * Pure domain transition: PENDING → WAITING
                 * No business logic leaks to the frontend.
                 */
                res = await apiClient.proposeDecision({
                    possibility_id: data.decision.possibility_id,
                    decisor_id: data.decision.decisor_id ?? SYSTEM_DECISOR_ID
                })
            } else {
                /**
                 * EXECUTE
                 * Allowed only from WAITING state.
                 * Domain enforces final execution semantics.
                 */
                res = await apiClient.executeDecision({
                    decision_id: data.decision.id,
                    executor_id: data.decision.decisor_id ?? SYSTEM_DECISOR_ID
                })
            }

            onRefresh(res)

        } catch (e: any) {
            /**
             * Institutional requirement:
             * Domain errors must be shown verbatim.
             */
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
        <div className="bg-secondary/20 border border-border/80 p-6 rounded-xl space-y-6 shadow-inner">
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-muted-foreground border-b border-border/50 pb-2">
                Execution Surface
            </h3>

            {/* API-driven Error Surface */}
            {apiError && (
                <div className="p-4 bg-destructive text-destructive-foreground rounded-lg text-sm border-2 border-destructive/80 space-y-2 shadow-lg animate-in slide-in-from-top-2">
                    <p className="font-black flex items-center gap-2 uppercase tracking-widest text-xs">
                        HTTP {apiError.status}
                        <span className="font-bold opacity-80">| DOMAIN REJECTION</span>
                    </p>
                    <p className="font-medium">{apiError.message}</p>
                    <pre className="text-[10px] mt-2 bg-black/40 p-3 rounded-md overflow-x-auto border border-white/10">
                        {apiError.details}
                    </pre>
                </div>
            )}

            <div className="flex flex-col sm:flex-row gap-4">
                <button
                    onClick={() => handleAction('propose')}
                    disabled={isLoading || apiError !== null || !canPropose}
                    className="flex-1 px-4 py-3 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20 disabled:opacity-50 disabled:pointer-events-none border-2 border-amber-500/50 rounded-lg font-black tracking-[0.1em] text-xs transition-colors shadow-sm"
                >
                    {isLoading
                        ? <Loader2 className="w-4 h-4 animate-spin mx-auto" />
                        : 'FORCE PROPOSE API'
                    }
                </button>

                <button
                    onClick={() => handleAction('execute')}
                    disabled={isLoading || apiError !== null || !canExecute}
                    className="flex-1 px-4 py-3 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 disabled:opacity-50 disabled:pointer-events-none border-2 border-emerald-500/50 rounded-lg font-black tracking-[0.1em] text-xs transition-colors shadow-sm"
                >
                    {isLoading
                        ? <Loader2 className="w-4 h-4 animate-spin mx-auto" />
                        : 'FORCE EXECUTE API'
                    }
                </button>
            </div>

            <div className="pt-2">
                <p className="text-[10px] text-muted-foreground/70 uppercase tracking-widest font-bold text-center">
                    Actions issue direct REST commands. Final outcomes are strictly determined by the domain backend.
                </p>
            </div>
        </div>
    )
}