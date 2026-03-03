export type DecisionLevel = 'L1' | 'L2' | 'L3'
export type DecisionStatus = 'PENDING' | 'WAITING' | 'EXECUTED' | 'KILLED' | 'UNDER_REVIEW'
export type PossibilityOrigin = 'HUMAN' | 'AI'
export type SystemState = 'NORMAL' | 'SAFE_MODE'
export type AlertLevel = 'INFO_GREEN' | 'WARNING_YELLOW' | 'WARNING_RED'

export interface PolicySignal {
    policy_name: string
    level: AlertLevel
    message: string
    context: Record<string, any>
}

export interface Possibility {
    id: string
    title: string
    description: string
    origin: PossibilityOrigin
    proposed_by: string
    status: string
    capabilities: string[]
    created_at: string
}

export interface Decision {
    id: string
    title: string
    possibility_id: string
    level: DecisionLevel
    horizon: string
    status: DecisionStatus
    decisor_id: string
    created_at: string
}

export interface PossibilityResponse {
    result: string
    possibility: Possibility
    policy_signals: PolicySignal[]
}

export interface DecisionResponse {
    result: string
    decision: Decision
    policy_signals: PolicySignal[]
}

export interface AgentEvaluation {
    agent_role: string
    score: number
    reasoning: string
    risk_exposure_score: number
    expected_lifespan_months: number | null
    confidence_level: number
}

export interface DecisionDossier {
    possibility_id: string
    agent_evaluations: AgentEvaluation[]
    tradeoffs_explicit: string[]
    points_of_disagreement: string[]
    synthesis_summary: string
    proposed_retained_capability: number
}

export interface ApiError {
    message: string
    details: string
    status: number
}

const BASE_URL = 'http://localhost:8000/decision'

// In-memory store for list view, since backend lacks a GET /all endpoint currently
const LOCAL_STORE = {
    decisions: [] as DecisionResponse[],
    possibilities: [] as PossibilityResponse[]
}

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
    const token = localStorage.getItem('aegis_token')
    const res = await fetch(`${BASE_URL}${path}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            ...options?.headers,
        }
    })

    if (!res.ok) {
        let errData
        try {
            errData = await res.json()
        } catch {
            errData = { message: 'Unknown Error', details: res.statusText }
        }
        throw { status: res.status, ...errData } as ApiError
    }

    return res.json()
}

export const apiClient = {
    async getSystemMode(): Promise<SystemState> {
        return fetchApi<SystemState>('/system/mode')
    },

    async createPossibility(payload: { title: string, description: string, origin: PossibilityOrigin, proposed_by: string }): Promise<PossibilityResponse> {
        const data = await fetchApi<PossibilityResponse>('/possibility', {
            method: 'POST',
            body: JSON.stringify(payload)
        })
        LOCAL_STORE.possibilities.push(data)
        return data
    },

    async proposeDecision(payload: { possibility_id: string, level: DecisionLevel, decisor_id: string }): Promise<DecisionResponse> {
        const data = await fetchApi<DecisionResponse>('/propose', {
            method: 'POST',
            body: JSON.stringify(payload)
        })
        LOCAL_STORE.decisions.push(data)
        return data
    },

    async executeDecision(payload: { decision_id: string, executor_id: string }): Promise<DecisionResponse> {
        const data = await fetchApi<DecisionResponse>('/execute', {
            method: 'POST',
            body: JSON.stringify(payload)
        })
        // Update local store
        const index = LOCAL_STORE.decisions.findIndex(d => d.decision.id === payload.decision_id)
        if (index >= 0) {
            LOCAL_STORE.decisions[index] = data
        }
        return data
    },

    async evaluatePossibility(payload: { possibility: Possibility, active_provider?: string, prompt_ref?: any }): Promise<DecisionDossier> {
        const evaluatePayload = {
            possibility: payload.possibility,
            active_provider: payload.active_provider || "ollama",
            prompt_ref: payload.prompt_ref || { system_prompt_id: "default", version: "1.0" }
        }
        return fetchApi<DecisionDossier>('/evaluate', {
            method: 'POST',
            body: JSON.stringify(evaluatePayload)
        })
    },

    // UI Helpers
    getLocalDecisions(): DecisionResponse[] {
        return LOCAL_STORE.decisions
    },

    getLocalPossibilities(): PossibilityResponse[] {
        return LOCAL_STORE.possibilities
    }
}
