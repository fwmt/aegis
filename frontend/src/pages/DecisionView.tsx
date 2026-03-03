import { useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { apiClient } from "@/api/client"
import type { DecisionResponse } from "@/api/client"
import { DossierViewer } from "@/components/DossierViewer"
import { ActionArea } from "@/components/ActionArea"
import { PolicySignalPanel } from "@/components/PolicySignalPanel"
import { ArrowLeft } from "lucide-react"

export function DecisionView() {
    const { id } = useParams()
    const navigate = useNavigate()
    const [data, setData] = useState<DecisionResponse | null>(null)

    useEffect(() => {
        // Mock finding the object locally
        const item = apiClient.getLocalDecisions().find(d => d.decision.id === id)
        if (item) setData(item)
    }, [id])

    if (!data) {
        return <div className="p-12 text-center text-muted-foreground">Decision Context Not Found in Session</div>
    }

    return (
        <div className="space-y-6 max-w-7xl mx-auto h-full flex flex-col">
            <button
                onClick={() => navigate("/")}
                className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground mb-4 w-fit transition-colors"
            >
                <ArrowLeft className="w-4 h-4" /> <span>Back to Roadmap</span>
            </button>

            <div className="flex items-center justify-between border-b border-border pb-4">
                <div className="space-y-1">
                    <h1 className="text-2xl font-bold tracking-tight">{data.decision.title}</h1>
                    <p className="text-sm font-mono text-muted-foreground uppercase">REV: {data.decision.id}</p>
                </div>
                <div className="px-3 py-1 bg-muted rounded border border-border text-sm font-bold uppercase tracking-widest">
                    STATE: {data.decision.status}
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* 2/3 DOSSIER & CONTEXT */}
                <div className="lg:col-span-2 space-y-8">
                    <DossierViewer data={data} />
                </div>

                {/* 1/3 GOVERNANCE SIGNALS & ACTIONS */}
                <div className="space-y-8">
                    <PolicySignalPanel signals={data.policy_signals} />
                    <ActionArea data={data} onRefresh={(newData) => setData(newData)} />
                </div>
            </div>
        </div>
    )
}
