/* =========================
 * CORE ENUMS & TYPES
 * ========================= */

export type DecisionLevel = 'L1' | 'L2' | 'L3'
export type DecisionStatus = 'PENDING' | 'WAITING' | 'EXECUTED' | 'KILLED' | 'UNDER_REVIEW'
export type PossibilityOrigin = 'HUMAN' | 'AI'
export type SystemState = 'NORMAL' | 'SAFE_MODE'
export type AlertLevel = 'INFO_GREEN' | 'WARNING_YELLOW' | 'WARNING_RED'

/* =========================
 * POLICY & DOMAIN SIGNALS
 * ========================= */

export interface PolicySignal {
    policy_name: string
    level: AlertLevel
    message: string
    context: Record<string, unknown>
}

/* =========================
 * POSSIBILITY
 * ========================= */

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

/* =========================
 * DECISION
 * ========================= */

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

/* =========================
 * AGENT EVALUATION
 * ========================= */

export interface AgentEvaluation {
    agent_role: string
    score: number
    technical_justification: string
    risk_exposure_score: number
    expected_lifespan_months: number | null
    confidence_level: number
}

/* =========================
 * DOSSIER
 * ========================= */

export interface DecisionDossier {
    possibility_id: string
    agent_evaluations: AgentEvaluation[]
    tradeoffs_explicit: string[]
    points_of_disagreement: string[]
    synthesis_summary: string
    proposed_retained_capability: number

    /* Forward-compatible / optional synthesis */
    decision_posture?: string
    blocking_reason?: string | null
    next_required_action?: string | null
}

/* =========================
 * API ERROR
 * ========================= */

export interface ApiError {
    message: string
    details: string
    status: number
}

/* =========================
 * API RESPONSES
 * ========================= */

export interface DecisionResponse {
    decision: Decision
    policy_signals: PolicySignal[]
    dossier?: DecisionDossier
    result?: string
}

export interface PossibilityResponse {
    result: string
    possibility: Possibility
    policy_signals: PolicySignal[]
}

/* =========================
 * SYSTEM STATUS
 * ========================= */

export interface FoundationalActResponse {
    present: boolean
    id?: string
    environment?: string
    organization_name?: string
    holding_name?: string
    initial_decisors?: string[]
    declaration?: string
    is_dev?: boolean
    created_at?: string
}

export interface SystemStatusResponse {
    environment: string
    lifecycle: string
    governance_state: string
    foundational_act: FoundationalActResponse
    database: { status: string; type: string }
    api: { status: string; version: string }
    ai_types: Record<string, any>
    observability: { telemetry: string; access_logs: string }
    warnings: string[]
}

export interface AISuggestionResponse {
    id: string
    suggestion_type: string
    technical_rationale: string
    data: Record<string, string>
    requires_decision: boolean
}

/* =========================
 * API CLIENT
 * ========================= */

// Backend base URL
const BASE_URL =
    (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000') + '/decision'

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
    const res = await fetch(`${BASE_URL}${path}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...options?.headers,
        },
    })

    if (!res.ok) {
        let errData: any
        try {
            errData = await res.json()
        } catch {
            errData = { message: 'Unknown Error', details: res.statusText }
        }
        throw {
            status: res.status,
            message: errData.message || 'API Error',
            details: errData.details || 'No details provided',
        } as ApiError
    }

    return res.json()
}

/* =========================
 * EXPORTED CLIENT
 * ========================= */

export const apiClient = {
    async getSystemMode(): Promise<SystemState> {
        return fetchApi<SystemState>('/system/mode', { cache: 'no-store' })
    },

    async createPossibility(payload: {
        title: string
        description: string
        origin: PossibilityOrigin
        proposed_by: string
    }): Promise<PossibilityResponse> {
        return fetchApi<PossibilityResponse>('/possibility', {
            method: 'POST',
            body: JSON.stringify(payload),
        })
    },

    /**
     * Full institutional evaluation.
     * Returns Decision + Dossier.
     */
    async evaluatePossibility(payload: {
        possibility: Possibility
        active_provider?: string
        prompt_ref?: { system_prompt_id: string; version: string }
    }): Promise<DecisionResponse> {
        const evaluatePayload = {
            possibility: payload.possibility,
            active_provider: payload.active_provider || 'ollama',
            prompt_ref: payload.prompt_ref || {
                system_prompt_id: 'default',
                version: '1.0',
            },
        }

        return fetchApi<DecisionResponse>('/evaluate', {
            method: 'POST',
            body: JSON.stringify(evaluatePayload),
        })
    },

    async proposeDecision(payload: {
        possibility_id: string
        decisor_id: string
    }): Promise<DecisionResponse> {
        return fetchApi<DecisionResponse>('/propose', {
            method: 'POST',
            body: JSON.stringify(payload),
        })
    },

    async executeDecision(payload: {
        decision_id: string
        executor_id: string
    }): Promise<DecisionResponse> {
        return fetchApi<DecisionResponse>('/execute', {
            method: 'POST',
            body: JSON.stringify(payload),
        })
    },

    async getDecisions(): Promise<DecisionResponse[]> {
        return fetchApi<DecisionResponse[]>('/', { cache: 'no-store' })
    },

    async getDecision(id: string): Promise<DecisionResponse> {
        return fetchApi<DecisionResponse>(`/${id}`, { cache: 'no-store' })
    },

    async getAnalytics(type: 'governance' | 'lifecycle' | 'intelligence' | 'risk'): Promise<any> {
        return fetchApi<any>(`/analytics/${type}`, { cache: 'no-store' })
    },

    async getSystemStatus(): Promise<SystemStatusResponse> {
        return fetchApi<SystemStatusResponse>('/system/status', { cache: 'no-store' })
    },

    async getAiSuggestions(): Promise<AISuggestionResponse[]> {
        return fetchApi<AISuggestionResponse[]>('/system/ai/suggestions', { cache: 'no-store' })
    }
}