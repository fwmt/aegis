/**
 * Auth Context — Identity Only
 * Stores JWT token and user identity. NO roles, NO permissions.
 * Authorization is exclusively the Domain's responsibility.
 */
import { createContext, useContext, useState, type ReactNode } from 'react'

interface AuthState {
    token: string | null
    userId: string | null
    email: string | null
    isAuthenticated: boolean
}

interface AuthContextType extends AuthState {
    login: (email: string, password: string) => Promise<void>
    logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

const AUTH_URL = 'http://localhost:8000/auth'

export function AuthProvider({ children }: { children: ReactNode }) {
    const [state, setState] = useState<AuthState>(() => {
        const token = localStorage.getItem('aegis_token')
        const userId = localStorage.getItem('aegis_user_id')
        const email = localStorage.getItem('aegis_email')
        return {
            token,
            userId,
            email,
            isAuthenticated: !!token
        }
    })

    const login = async (email: string, password: string) => {
        const res = await fetch(`${AUTH_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        })

        if (!res.ok) {
            const err = await res.json()
            throw new Error(err.details || 'Authentication failed')
        }

        const data = await res.json()
        localStorage.setItem('aegis_token', data.token)
        localStorage.setItem('aegis_user_id', data.user_id)
        localStorage.setItem('aegis_email', data.email)
        setState({
            token: data.token,
            userId: data.user_id,
            email: data.email,
            isAuthenticated: true
        })
    }

    const logout = () => {
        localStorage.removeItem('aegis_token')
        localStorage.removeItem('aegis_user_id')
        localStorage.removeItem('aegis_email')
        setState({ token: null, userId: null, email: null, isAuthenticated: false })
    }

    return (
        <AuthContext.Provider value={{ ...state, login, logout }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    const ctx = useContext(AuthContext)
    if (!ctx) throw new Error('useAuth must be used within AuthProvider')
    return ctx
}

/**
 * Returns headers with Bearer token for authenticated API calls.
 * NO roles, NO permissions are sent — only identity.
 */
export function getAuthHeaders(): Record<string, string> {
    const token = localStorage.getItem('aegis_token')
    if (!token) return {}
    return { 'Authorization': `Bearer ${token}` }
}
