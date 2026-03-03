/**
 * Analytics API Client — READ-ONLY
 * No POST, PUT, DELETE. No mutations. Pure GET fetches.
 */

const ANALYTICS_URL = 'http://localhost:8000/analytics'

async function fetchAnalytics<T>(path: string): Promise<T> {
    const res = await fetch(`${ANALYTICS_URL}${path}`, {
        headers: { 'Content-Type': 'application/json' }
    })
    if (!res.ok) {
        throw new Error(`Analytics fetch failed: ${res.statusText}`)
    }
    return res.json()
}

export interface GovernanceHealth {
    system_state: string
    total_users: number
    active_decisors: number
    decisions_by_level: Record<string, number>
    decisions_by_status: Record<string, number>
    waiting_decisions_count: number
    l3_decisions_per_decisor: Array<{ decisor_id: string; count: number }>
}

export interface DecisionLifecycle {
    status_distribution: Record<string, number>
    total_decisions: number
    total_versions: number
    decisions_with_multiple_versions: number
    version_counts: Array<{ decision_id: string; versions: number; first_seen: string; last_seen: string }>
    recent_decisions: Array<{ id: string; title: string; level: string; status: string; created_at: string }>
}

export interface IntelligenceMemory {
    total_ai_interactions: number
    interactions_per_model: Record<string, number>
    cr_timeline: Array<{ decision_id: string; cr: number; timestamp: string }>
    recent_interactions: Array<{ model: string; capability: string; prompt_ref: string; input_hash: string; output_hash: string; timestamp: string }>
}

export interface RiskConflict {
    total_contracts: number
    avg_cr: number
    cr_distribution: Array<{ bucket: string; count: number }>
    high_risk_decisions: Array<{ decision_id: string; level: string; cr: number; timestamp: string }>
    decisions_by_level_and_status: Array<{ level: string; status: string; count: number }>
}

export const analyticsClient = {
    getGovernance: () => fetchAnalytics<GovernanceHealth>('/governance'),
    getLifecycle: () => fetchAnalytics<DecisionLifecycle>('/lifecycle'),
    getIntelligence: () => fetchAnalytics<IntelligenceMemory>('/intelligence'),
    getRisk: () => fetchAnalytics<RiskConflict>('/risk'),
}
