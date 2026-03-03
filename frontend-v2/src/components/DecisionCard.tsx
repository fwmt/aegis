'use client'

import type { DecisionResponse } from "@/lib/api"
import { ShieldAlert, AlertCircle, CheckCircle2 } from "lucide-react"
import { useRouter } from "next/navigation"

import { useState, useRef } from "react"

export function DecisionCard({ data }: { data: DecisionResponse }) {
    const router = useRouter()
    const cardRef = useRef<HTMLDivElement>(null)
    const { decision, policy_signals, result } = data

    const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
        if (!cardRef.current) return
        const rect = cardRef.current.getBoundingClientRect()
        const x = e.clientX - rect.left
        const y = e.clientY - rect.top
        cardRef.current.style.setProperty("--mouse-x", `${x}px`)
        cardRef.current.style.setProperty("--mouse-y", `${y}px`)
    }

    const getStatusBlock = () => {
        // Institutional color tokens
        switch (decision.status) {
            case 'EXECUTED': return "bg-emerald-500/10 text-emerald-500 border-emerald-500/50"
            case 'WAITING': return "bg-amber-500/20 text-amber-500 border-amber-500/50"
            case 'KILLED': return "bg-rose-500/20 text-rose-500 border-rose-500/50"
            case 'UNDER_REVIEW': return "bg-cyan-500/20 text-cyan-500 border-cyan-500/50"
            default: return "bg-muted text-muted-foreground border-border"
        }
    }

    const hasRedSignal = policy_signals?.some(s => s.level === 'WARNING_RED')
    const hasYellowSignal = policy_signals?.some(s => s.level === 'WARNING_YELLOW')

    return (
        <div
            ref={cardRef}
            onMouseMove={handleMouseMove}
            onClick={() => router.push(`/decision/${decision.id}`)}
            className="flex flex-col gap-2 p-5 glass-panel holographic-hover group cursor-pointer"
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
                    Decisor: <code className="bg-background px-1 rounded">{decision.decisor_id?.substring(0, 8)}...</code>
                </span>
                <div className="ml-auto flex items-center gap-1">
                    {hasRedSignal && <span title="RED Policy Signals Attached"><ShieldAlert className="w-4 h-4 text-destructive" /></span>}
                    {hasYellowSignal && !hasRedSignal && <span title="YELLOW Policy Signals Attached"><AlertCircle className="w-4 h-4 text-amber-500" /></span>}
                    {!hasRedSignal && !hasYellowSignal && <span title="Clean Domain State"><CheckCircle2 className="w-4 h-4 text-emerald-500" /></span>}
                </div>
            </div>

            {result && result !== decision.status && (
                <div className="text-[10px] text-destructive font-mono mt-1 border-t border-border pt-1">
                    API Result Delta: {result}
                </div>
            )}
        </div>
    )
}
