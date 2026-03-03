/**
 * Login Page — Identity Only
 * Simple email/password form. Does NOT hide buttons, disable actions,
 * or infer permissions. Authentication is strictly "who are you?"
 */
import { useState } from 'react'
import { useAuth } from '@/auth/AuthContext'
import { Shield, LogIn, AlertCircle } from 'lucide-react'

export function Login() {
    const { login } = useAuth()
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [error, setError] = useState<string | null>(null)
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setError(null)
        setLoading(true)

        try {
            await login(email, password)
        } catch (err: any) {
            setError(err.message || 'Authentication failed')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="flex items-center justify-center min-h-screen bg-background">
            <div className="w-full max-w-sm">
                {/* Logo */}
                <div className="flex items-center justify-center gap-2 mb-8">
                    <Shield className="w-6 h-6 text-emerald-500" />
                    <span className="text-xl font-semibold text-foreground tracking-wide">Aegis OS</span>
                </div>

                <div className="bg-card border border-border/50 rounded-lg p-6">
                    <div className="mb-5">
                        <h1 className="text-sm font-semibold text-foreground">Sign In</h1>
                        <p className="text-xs text-muted-foreground mt-0.5">
                            Identity verification only — authorization is institutional
                        </p>
                    </div>

                    {error && (
                        <div className="bg-destructive/10 border border-destructive/30 rounded-md p-3 mb-4 flex items-start gap-2">
                            <AlertCircle className="w-4 h-4 text-destructive mt-0.5 shrink-0" />
                            <p className="text-xs text-destructive">{error}</p>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-3">
                        <div>
                            <label className="text-xs text-muted-foreground block mb-1">Email</label>
                            <input
                                id="login-email"
                                type="email"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                className="w-full bg-input border border-border rounded-md px-3 py-2 text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                                placeholder="founder@aegis.os"
                                required
                            />
                        </div>
                        <div>
                            <label className="text-xs text-muted-foreground block mb-1">Password</label>
                            <input
                                id="login-password"
                                type="password"
                                value={password}
                                onChange={e => setPassword(e.target.value)}
                                className="w-full bg-input border border-border rounded-md px-3 py-2 text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                                placeholder="••••••••"
                                required
                            />
                        </div>
                        <button
                            id="login-submit"
                            type="submit"
                            disabled={loading}
                            className="w-full bg-primary text-primary-foreground rounded-md px-3 py-2 text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50 flex items-center justify-center gap-2"
                        >
                            <LogIn className="w-4 h-4" />
                            {loading ? 'Authenticating...' : 'Sign In'}
                        </button>
                    </form>

                    <p className="text-[10px] text-muted-foreground mt-4 text-center">
                        DEV: founder@aegis.os / aegis2025
                    </p>
                </div>

                <p className="text-[10px] text-muted-foreground mt-4 text-center">
                    This login identifies you. It grants no authority.
                    <br />
                    All permissions are institutional.
                </p>
            </div>
        </div>
    )
}
