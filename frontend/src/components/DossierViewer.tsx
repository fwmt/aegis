import type { DecisionResponse } from "@/api/client"
import { AlertTriangle, Clock } from "lucide-react"

export function DossierViewer({ data }: { data: DecisionResponse }) {
    const { decision } = data

    const renderEmptyTab = (label: string) => (
        <div className="p-8 text-center text-sm text-muted-foreground bg-muted/20 border border-dashed rounded-md">
            No <strong>{label}</strong> data attached to this dossier revision.
        </div>
    )

    return (
        <div className="flex flex-col gap-6">
            <div className="flex items-center gap-2 mb-2 pb-4 border-b border-border">
                <AlertTriangle className="w-4 h-4 text-amber-500" />
                <span className="text-xs uppercase tracking-widest text-muted-foreground font-semibold">
                    Read-Only Institutional Record
                </span>
            </div>

            <div className="space-y-6">
                <section>
                    <h3 className="font-mono text-xs uppercase tracking-wider text-muted-foreground mb-2">Context</h3>
                    <div className="bg-card border border-border p-4 rounded-md text-sm text-foreground space-y-2 leading-relaxed">
                        <p><strong>Title:</strong> {decision.title}</p>
                        <p><strong>Level:</strong> {decision.level}</p>
                        <p><strong>Status:</strong> {decision.status}</p>
                        <p className="flex items-center gap-1 mt-4 text-xs">
                            <Clock className="w-3 h-3" />
                            Registered Context Horizon: {decision.horizon}
                        </p>
                    </div>
                </section>

                <section>
                    <h3 className="font-mono text-xs uppercase tracking-wider text-muted-foreground mb-2">DecisionContract</h3>
                    {renderEmptyTab("Contract Details")}
                </section>

                <section>
                    <h3 className="font-mono text-xs uppercase tracking-wider text-muted-foreground mb-2">Accepted Risks</h3>
                    {renderEmptyTab("Risk Registry")}
                </section>

                <section>
                    <h3 className="font-mono text-xs uppercase tracking-wider text-muted-foreground mb-2">Responsibilities</h3>
                    <div className="bg-card border border-border p-4 rounded-md text-sm text-foreground opacity-80">
                        <p><strong>Decisor:</strong> {decision.decisor_id}</p>
                    </div>
                </section>

                <section>
                    <h3 className="font-mono text-xs uppercase tracking-wider text-muted-foreground mb-2">Events & Incidents</h3>
                    {renderEmptyTab("Event Log")}
                </section>
            </div>
        </div>
    )
}
