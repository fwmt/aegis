import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { apiClient } from "@/api/client"
import type { PossibilityResponse, ApiError } from "@/api/client"
import { PolicySignalPanel } from "@/components/PolicySignalPanel"
import { Loader2 } from "lucide-react"

export function CreatePossibility() {
    const navigate = useNavigate()
    const [title, setTitle] = useState("")
    const [description, setDescription] = useState("")
    const [isLoading, setIsLoading] = useState(false)
    const [resultData, setResultData] = useState<PossibilityResponse | null>(null)
    const [dossierData, setDossierData] = useState<any | null>(null)
    const [apiError, setApiError] = useState<ApiError | null>(null)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setIsLoading(true)
        setApiError(null)
        setResultData(null)

        try {
            // Hardcoded strictly for demo MVP context matching Founder
            const res = await apiClient.createPossibility({
                title,
                description,
                origin: "HUMAN",
                proposed_by: "550e8400-e29b-41d4-a716-446655440000" // Requires actual UUID locally
            })
            setResultData(res)

            // Fetch AI Evaluation
            const evalRes = await apiClient.evaluatePossibility({ possibility: res.possibility })
            setDossierData(evalRes)

        } catch (e: any) {
            setApiError({
                status: e.status || 500,
                message: e.message || 'Unknown Backend Failure',
                details: e.details || ''
            })
        } finally {
            setIsLoading(false)
        }
    }

    return (
        <div className="max-w-3xl mx-auto space-y-6">
            <div>
                <h1 className="text-2xl font-bold tracking-tight mb-2">Draft Possibility</h1>
                <p className="text-muted-foreground text-sm">
                    Register a new structural idea. The Governance Engine will evaluate signals instantly.
                </p>
            </div>

            {apiError && (
                <div className="p-4 bg-destructive text-destructive-foreground rounded-md text-sm border border-destructive/80 space-y-2">
                    <p className="font-bold flex items-center gap-2">
                        HTTP {apiError.status} | REJECTED BY DOMAIN
                    </p>
                    <p>{apiError.message}</p>
                    {apiError.details && <pre className="text-[10px] bg-black/20 p-2 mt-2">{apiError.details}</pre>}
                </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-6 border border-border bg-card p-6 rounded-md">
                <div className="space-y-2">
                    <label className="text-sm font-semibold uppercase tracking-widest text-muted-foreground">Title</label>
                    <input
                        required
                        type="text"
                        placeholder="e.g. Migrate Core Systems"
                        value={title}
                        onChange={e => setTitle(e.target.value)}
                        className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                    />
                </div>

                <div className="space-y-2">
                    <label className="text-sm font-semibold uppercase tracking-widest text-muted-foreground">Description</label>
                    <textarea
                        required
                        rows={4}
                        placeholder="Detail the structural change..."
                        value={description}
                        onChange={e => setDescription(e.target.value)}
                        className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                    />
                </div>

                <button
                    disabled={isLoading}
                    type="submit"
                    className="w-full inline-flex items-center justify-center rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 bg-primary text-primary-foreground hover:bg-primary/90 h-10 px-4 py-2"
                >
                    {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "SUBMIT DRAFT & EVALUATE"}
                </button>
            </form>

            {resultData && resultData.policy_signals.length > 0 && (
                <PolicySignalPanel signals={resultData.policy_signals} />
            )}

            {dossierData && (
                <div className="space-y-6 mt-8 p-6 bg-card border border-border rounded-md">
                    <h2 className="text-xl font-bold tracking-tight">AI Deliberation Dossier</h2>
                    <p className="text-sm text-muted-foreground">The institutional instruments have evaluated this draft possibility.</p>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-4">
                        <div className="space-y-4">
                            <h3 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground border-b border-border pb-2">Synthesis Summary</h3>
                            <p className="text-sm">{dossierData.synthesis_summary}</p>

                            <h3 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground border-b border-border pb-2 mt-6">Explicit Tradeoffs</h3>
                            <ul className="list-disc list-inside text-sm space-y-1 text-amber-500/80">
                                {dossierData.tradeoffs_explicit.map((t: string, i: number) => <li key={i}>{t}</li>)}
                            </ul>
                        </div>

                        <div className="space-y-4">
                            <h3 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground border-b border-border pb-2">Agent Evaluations</h3>
                            <div className="space-y-3">
                                {dossierData.agent_evaluations.map((agent: any, i: number) => (
                                    <div key={i} className="bg-muted/10 p-3 rounded border border-border text-sm">
                                        <div className="flex justify-between items-center font-bold mb-1">
                                            <span>{agent.agent_role}</span>
                                            <span className={agent.score > 70 ? 'text-emerald-500' : 'text-amber-500'}>{agent.score}/100</span>
                                        </div>
                                        <p className="text-xs text-muted-foreground">{agent.reasoning}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>

                    <div className="mt-8 flex gap-4 border-t border-border pt-6">
                        <button
                            onClick={async () => {
                                setIsLoading(true)
                                try {
                                    const decisionRes = await apiClient.proposeDecision({
                                        possibility_id: resultData!.possibility.id,
                                        level: "L3",
                                        decisor_id: "550e8400-e29b-41d4-a716-446655440000"
                                    })
                                    navigate(`/decision/${decisionRes.decision.id}`)
                                } catch (e: any) {
                                    setApiError(e)
                                    setIsLoading(false)
                                }
                            }}
                            disabled={isLoading}
                            className="flex-1 px-4 py-2 bg-primary text-primary-foreground font-semibold rounded hover:bg-primary/90 transition-colors"
                        >
                            PROMOTE L3 DECISION
                        </button>
                    </div>
                </div>
            )}
        </div>
    )
}
