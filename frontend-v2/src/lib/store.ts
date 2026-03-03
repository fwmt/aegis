import { create } from 'zustand'
import { persist } from 'zustand/middleware'

const AUTH_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000') + '/auth'

interface AuthState {
    token: string | null
    userId: string | null
    email: string | null
    isAuthenticated: boolean
    login: (email: string, password: string) => Promise<void>
    logout: () => void
}

export const useAuthStore = create<AuthState>()(
    persist(
        (set) => ({
            token: null,
            userId: null,
            email: null,
            isAuthenticated: false,

            login: async (email, password) => {
                const res = await fetch(`${AUTH_URL}/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                })

                if (!res.ok) {
                    const err = await res.json().catch(() => ({}))
                    throw new Error(err.details || 'Authentication failed')
                }

                const data = await res.json()
                set({
                    token: data.token,
                    userId: data.user_id,
                    email: data.email,
                    isAuthenticated: true
                })
            },

            logout: () => {
                set({ token: null, userId: null, email: null, isAuthenticated: false })
            }
        }),
        {
            name: 'aegis-auth-storage',
        }
    )
)

export function getAuthHeaders(): Record<string, string> {
    const token = useAuthStore.getState().token
    if (!token) return {}
    return { 'Authorization': `Bearer ${token}` }
}
