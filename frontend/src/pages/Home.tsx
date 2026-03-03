import { useEffect, useState } from "react"
import { apiClient } from "@/api/client"
import type { DecisionResponse } from "@/api/client"
import { DecisionCard } from "@/components/DecisionCard"

export function Home() {
    const [decisions, setDecisions] = useState<DecisionResponse[]>([])

    useEffect(() => {
        // Mock polling since we don't have a real persistent DB listed in the API
        const load = () => {
            setDecisions(apiClient.getLocalDecisions())
        }
        load()
        const interval = setInterval(load, 2000)
        return () => clearInterval(interval)
    }, [])

    const renderGroup = (title: string, items: DecisionResponse[]) => (
        <div className="space-y-4">
            <h2 className="text-xl font-semibold tracking-tight uppercase border-b border-border pb-2">{title}</h2>
            {items.length === 0 ? (
                <div className="text-sm text-muted-foreground italic p-4 border border-dashed rounded bg-background/50">
                    No decisions in this horizon.
                </div>
            ) : (
                <div className="grid gap-4 md:grid-cols-2">
                    {items.map(d => (
                        <DecisionCard key={d.decision.id} data={d} />
                    ))}
                </div>
            )}
        </div>
    )

    const nowDecisions = decisions.filter(d => d.decision.horizon === 'NOW')
    const nextDecisions = decisions.filter(d => d.decision.horizon === 'NEXT')
    const laterDecisions = decisions.filter(d => d.decision.horizon === 'LATER')

    return (
        <div className="space-y-12">
            <div>
                <h1 className="text-2xl font-bold tracking-tight mb-2">Roadmap</h1>
                <p className="text-muted-foreground text-sm">
                    Institutional view of decisions grouped by horizon.
                    Sorting by priority is strictly prohibited by Governance rules.
                </p>
            </div>

            <div className="space-y-10">
                {renderGroup('NOW Horizon', nowDecisions)}
                {renderGroup('NEXT Horizon', nextDecisions)}
                {renderGroup('LATER Horizon', laterDecisions)}
            </div>
        </div>
    )
}
