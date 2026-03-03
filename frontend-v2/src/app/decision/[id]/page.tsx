'use client'

import { useQuery } from "@tanstack/react-query"
import { useParams, useRouter } from "next/navigation"
import { apiClient } from "@/lib/api"
import type { DecisionResponse } from "@/lib/api"
import { DossierViewer } from "@/components/DossierViewer"
import { ActionArea } from "@/components/ActionArea"
import { PolicySignalPanel } from "@/components/PolicySignalPanel"
import { ArrowLeft, GitCommit } from "lucide-react"

export default function DecisionView() {
    const params = useParams()
    const id = params.id as string
    const router = useRouter()

    const { data, isLoading, error } = useQuery({
        queryKey: ['decision', id],
        queryFn: () => apiClient.getDecision(id),
        enabled: !!id,
        refetchInterval: 10000
    })

    if (isLoading) {
        return <div className="p-24 text-center text-[10px] font-black uppercase tracking-[0.5em] text-muted-foreground mt-20 animate-pulse">[ RETRIEVING INSTITUTIONAL DOSSIER ]</div>
    }

    if (error || !data) {
        return (
            <div className="p-24 text-center mt-20 space-y-4">
                <p className="text-[10px] font-black uppercase tracking-widest text-rose-500">CRITICAL: DOSSIER UNREACHABLE</p>
                <p className="text-muted-foreground text-[10px] font-mono uppercase tracking-tighter">Instance ID {id} does not exist in the current institutional domain.</p>
                <button
                    onClick={() => router.push("/")}
                    className="text-[9px] font-black uppercase tracking-widest text-primary border border-primary/20 px-4 py-2 rounded hover:bg-primary/5 transition-all"
                >
                    Return to Timeline
                </button>
            </div>
        )
    }

    return (
        <div className="space-y-8 max-w-7xl mx-auto pb-24 mt-4 relative">
            {/* Background embellishment */}
            <div className="absolute top-0 right-0 w-96 h-96 bg-primary/5 rounded-full blur-[100px] pointer-events-none -mr-32 -mt-32" />

            <button
                onClick={() => router.push("/")}
                className="flex items-center gap-2 text-xs font-black tracking-widest uppercase text-muted-foreground hover:text-foreground mb-8 w-fit transition-all bg-card border border-border/50 px-4 py-2 rounded shadow-sm hover:shadow"
            >
                <ArrowLeft className="w-4 h-4" /> <span>Back to Roadmap Timeline</span>
            </button>

            <div className="flex flex-col md:flex-row md:items-end justify-between border-b-2 border-border/50 pb-6 gap-4">
                <div className="space-y-2">
                    <div className="flex items-center gap-2 mb-2">
                        <GitCommit className="w-4 h-4 text-primary" />
                        <p className="text-xs font-black text-muted-foreground uppercase tracking-[0.2em]">Decision Revision</p>
                    </div>
                    <h1 className="text-3xl font-black tracking-tight text-foreground">{data.decision.title}</h1>
                    <p className="text-sm font-mono font-bold text-muted-foreground bg-muted/30 w-fit px-2 py-0.5 rounded border border-border/50">REV: {data.decision.id}</p>
                </div>
                <div className="px-4 py-2 bg-primary/10 rounded-lg border-2 border-primary/20 text-xs font-black uppercase tracking-[0.2em] text-primary shadow-sm h-fit">
                    STATE: {data.decision.status}
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 pt-4">
                {/* 2/3 DOSSIER & CONTEXT */}
                <div className="lg:col-span-2 space-y-8">
                    <DossierViewer data={data} />
                </div>

                {/* 1/3 GOVERNANCE SIGNALS & ACTIONS */}
                <div className="space-y-8">
                    <PolicySignalPanel signals={data.policy_signals} />
                    <ActionArea data={data} onRefresh={() => { }} />
                </div>
            </div>
        </div>
    )
}
